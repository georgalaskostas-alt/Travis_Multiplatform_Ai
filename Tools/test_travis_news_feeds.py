"""Public-feed collector fixtures; no outbound network."""
from datetime import datetime, timezone
from email.utils import format_datetime
from unittest.mock import patch, MagicMock
import unittest

import travis_news_feeds as feeds

T = 1800000000000
DATE = format_datetime(datetime.fromtimestamp((T - 1000) / 1000, tz=timezone.utc))
URL = "https://www.federalreserve.gov/newsevents/test.htm"


def item(title="Synthetic fixture", url=URL, published=DATE):
    return f"<item><title>{title}</title><link>{url}</link><pubDate>{published}</pubDate></item>"


def rss(*items):
    return ('<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel>' +
            "".join(items) + '</channel></rss>').encode()


class FeedTests(unittest.TestCase):
    def parse(self, *items):
        return feeds.parse("fed-monetary", rss(*items), T)

    def test_publisher_time_and_no_signal(self):
        result = self.parse(item())
        event = result["candidates"][0]
        self.assertEqual(event["published_ms"], (T - 1000))
        self.assertEqual(event["source_url"], URL)
        self.assertEqual(event["revision"], 1)
        self.assertEqual(set(event["impact"]), set(feeds.SYMBOLS))
        self.assertTrue(all(v == {"direction": "unknown", "confidence_bps": 0}
                            for v in event["impact"].values()))
        self.assertFalse(result["publisher_timestamp_independently_verified"])
        self.assertFalse(result["execution_authorized"])

    def test_exact_and_conflicting_duplicates(self):
        self.assertEqual(len(self.parse(item(), item())["candidates"]), 1)
        result = self.parse(item(), item(title="Changed"))
        self.assertEqual(result["candidates"], [])
        self.assertEqual(result["rejected"]["conflicting_duplicate"], 2)

    def test_timestamp_timezone_and_publication_required(self):
        for value in ("", "2027-01-15", "2027-01-15T08:00:00",
                      DATE.replace("+0000", "-0000"), "2027-01-15T08:00:00-00:00"):
            with self.subTest(value=value):
                self.assertEqual(self.parse(item(published=value))["candidates"], [])
        self.assertEqual(self.parse(item().replace("<pubDate>" + DATE + "</pubDate>", ""))["candidates"], [])
        self.assertEqual(feeds.timestamp("2027-01-15T08:00:00+02:00"),
                         feeds.timestamp("2027-01-15T06:00:00Z"))

    def test_future_and_old(self):
        for delta in (1000, -31 * 86400000):
            published = format_datetime(datetime.fromtimestamp((T + delta) / 1000,
                                                                tz=timezone.utc))
            self.assertEqual(self.parse(item(published=published))["candidates"], [])

    def test_pinned_url_scope(self):
        for url in ("http://www.federalreserve.gov/a", "https://other.invalid/a",
                    "https://www.federalreserve.gov.evil/a", "//evil.invalid/a",
                    "https://x@www.federalreserve.gov/a", "https://www.federalreserve.gov:81/a",
                    "https://www.federalreserve.gov/a?x=1", "https://www.federalreserve.gov/a#x"):
            with self.subTest(url=url):
                self.assertEqual(self.parse(item(url=url))["candidates"], [])
        self.assertEqual(self.parse(item(url="/release"))["candidates"][0]["source_url"],
                         "https://www.federalreserve.gov/release")

    def test_dtd_and_non_utf8(self):
        for raw in (b'<!DOCTYPE rss [<!ENTITY x "x">]>' + rss(item()),
                    rss(item()).decode().encode("utf-16"), b"<html>not RSS</html>",
                    b" " * (feeds.MAX_BYTES + 1)):
            with self.assertRaises(feeds.FeedError):
                feeds.parse("fed-monetary", raw, T)

    def test_no_html_or_oversize_title(self):
        for title in ("&lt;b&gt;Test&lt;/b&gt;", "x" * 241):
            self.assertEqual(self.parse(item(title=title))["candidates"], [])

    def test_bounded_and_ordered(self):
        result = self.parse(*(item(url=URL + str(i)) for i in range(40)))
        self.assertEqual(len(result["candidates"]), feeds.MAX_CANDIDATES)
        self.assertTrue(result["truncated"])
        identities = [x["source_event_id"] for x in result["candidates"]]
        self.assertEqual(identities, sorted(identities))
        with self.assertRaises(feeds.FeedError):
            self.parse(*(item() for _ in range(feeds.MAX_ITEMS + 1)))

    def test_atom_requires_published_not_updated(self):
        iso = datetime.fromtimestamp((T - 1000) / 1000, timezone.utc).isoformat()
        raw = f'<feed xmlns="http://www.w3.org/2005/Atom"><entry><title>Fixture</title><link href="{URL}"/><published>{iso}</published></entry></feed>'.encode()
        self.assertEqual(len(feeds.parse("fed-monetary", raw, T)["candidates"]), 1)
        self.assertEqual(feeds.parse("fed-monetary", raw.replace(b"published", b"updated"), T)["candidates"], [])

    def test_rdf_requires_explicit_issued(self):
        iso = datetime.fromtimestamp((T - 1000) / 1000, timezone.utc).isoformat()
        raw = f'<rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#" xmlns="http://purl.org/rss/1.0/" xmlns:dcterms="http://purl.org/dc/terms/"><item><title>Fixture</title><link>{URL}</link><dcterms:issued>{iso}</dcterms:issued></item></rdf:RDF>'.encode()
        self.assertEqual(len(feeds.parse("fed-monetary", raw, T)["candidates"]), 1)
        self.assertEqual(feeds.parse("fed-monetary", raw.replace(b"issued", b"date"), T)["candidates"], [])

    def test_fetch_pinned_and_bounded(self):
        with patch.object(feeds.http.client, "HTTPSConnection") as factory:
            connection = factory.return_value
            response = connection.getresponse.return_value
            response.status = 200
            response.getheader.side_effect = lambda name, default=None: default
            response.read.return_value = rss(item())
            body, _ = feeds.fetch("fed-monetary")
            self.assertEqual(body, rss(item()))
            self.assertEqual(factory.call_args.args, ("www.federalreserve.gov", 443))
            self.assertEqual(connection.request.call_args.args[:2], ("GET", "/feeds/press_monetary.xml"))
            response.read.assert_called_once_with(feeds.MAX_BYTES + 1)
            connection.close.assert_called_once()

    def test_no_redirect_retry_or_compression(self):
        for status, encoding in ((302, "identity"), (429, "identity"), (403, "identity"), (200, "gzip")):
            with patch.object(feeds.http.client, "HTTPSConnection") as factory:
                conn = factory.return_value
                response = conn.getresponse.return_value
                response.status = status
                response.getheader.side_effect = lambda name, default=None: encoding if name == "Content-Encoding" else default
                with self.assertRaises(feeds.FeedError):
                    feeds.fetch("sec-press")
                conn.request.assert_called_once()
                response.read.assert_not_called()
                conn.close.assert_called_once()


if __name__ == "__main__":
    unittest.main()
