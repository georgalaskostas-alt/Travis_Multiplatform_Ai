#!/usr/bin/env python3
"""One-shot public publisher-feed collection for AEGIS research only."""
import argparse
from collections import Counter
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
import hashlib
import http.client
import json
import re
import ssl
import time
from urllib.parse import urljoin, urlsplit
import xml.etree.ElementTree as ET

SOURCES = {
    "fed-monetary": ("https://www.federalreserve.gov/feeds/press_monetary.xml", "macro"),
    "ecb-press": ("https://www.ecb.europa.eu/rss/press.html", "macro"),
    "sec-press": ("https://www.sec.gov/news/pressreleases.rss", "regulation"),
}
SYMBOLS = ("BTCUSDT", "ETHUSDT", "SOLUSDT", "XRPUSDT")
MAX_BYTES = 1024 * 1024
MAX_ITEMS = 200
MAX_CANDIDATES = 25
LOOKBACK_MS = 30 * 86400000
ATOM = "{http://www.w3.org/2005/Atom}"
RSS1 = "{http://purl.org/rss/1.0/}"
RDF = "{http://www.w3.org/1999/02/22-rdf-syntax-ns#}"
DCTERMS = "{http://purl.org/dc/terms/}"


class FeedError(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise FeedError(message)


def fetch(source_id):
    """Fixed HTTPS destination; no redirects, proxy, cookies, or article fetches."""
    url, _ = SOURCES[source_id]
    target = urlsplit(url)
    connection = http.client.HTTPSConnection(target.hostname, 443, timeout=12,
                                             context=ssl.create_default_context())
    try:
        connection.request("GET", target.path, headers={
            "User-Agent": "TRAVIS-AEGIS-Research-Feed/0.1",
            "Accept": "application/rss+xml, application/atom+xml, application/xml, text/xml, */*;q=0.1",
            "Accept-Encoding": "identity",
            "Connection": "close",
        })
        response = connection.getresponse()
        require(response.status == 200, f"HTTP status {response.status}; no redirect/retry")
        require(response.getheader("Content-Encoding", "identity").lower() == "identity",
                "unsupported content encoding")
        length = response.getheader("Content-Length")
        if length is not None:
            require(length.isascii() and length.isdecimal() and len(length) <= 10
                    and int(length) <= MAX_BYTES, "invalid or oversized Content-Length")
        raw = response.read(MAX_BYTES + 1)
        require(0 < len(raw) <= MAX_BYTES, "invalid or oversized feed")
        return raw, time.time_ns() // 1000000
    finally:
        connection.close()


def timestamp(value):
    """Only publisher-supplied timestamps with a known UTC offset; no date guessing."""
    require(isinstance(value, str) and 0 < len(value) <= 100, "missing publication timestamp")
    value = value.strip()
    try:
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{1,6})?(?:Z|[+-]\d{2}:\d{2})", value):
            require(not value.endswith("-00:00"), "unknown publication timezone")
            dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
        else:
            # RFC 822/2822: require explicit numeric offset, GMT or UTC.
            require(bool(re.search(r"(?:[+-]\d{4}|GMT|UTC)$", value, re.ASCII))
                    and not value.endswith("-0000"), "unknown publication timezone")
            dt = parsedate_to_datetime(value)
        require(dt.tzinfo is not None and dt.utcoffset() is not None, "unknown publication timezone")
        delta = dt.astimezone(timezone.utc) - datetime(1970, 1, 1, tzinfo=timezone.utc)
        millis = (delta.days * 86400 + delta.seconds) * 1000 + delta.microseconds // 1000
        require(0 < millis <= 253402300799999, "invalid publication timestamp")
        return millis
    except (ValueError, TypeError, OverflowError) as exc:
        raise FeedError("invalid or ambiguous publication timestamp") from exc


def exactly(element, tag):
    children = element.findall(tag)
    require(len(children) == 1, "missing or ambiguous field")
    return children[0]


def plain(element, tag):
    node = exactly(element, tag)
    require(not list(node) and node.text is not None, "missing or structured field")
    return node.text.strip()


def article_url(value, feed_url):
    require(isinstance(value, str) and 0 < len(value) <= 2048
            and not any(c.isspace() or ord(c) < 32 or ord(c) == 127 or c == "\\" for c in value),
            "unsafe article URL")
    require(value.startswith("https://") or (value.startswith("/") and not value.startswith("//")),
            "article URL must be HTTPS or root relative")
    try:
        url = urljoin(feed_url, value)
        parts = urlsplit(url)
        require(parts.scheme == "https" and parts.hostname == urlsplit(feed_url).hostname
                and parts.username is None and parts.password is None
                and parts.port in (None, 443) and bool(parts.path) and parts.path != "/"
                and not parts.query and not parts.fragment and len(url) <= 2048,
                "article URL outside pinned publisher scope")
        # Strip only explicit default port; never follow or guess alternate URLs.
        return "https://" + parts.hostname + parts.path
    except ValueError as exc:
        raise FeedError("invalid article URL") from exc


def rss_items(root):
    if root.tag == "rss":
        require(root.get("version") == "2.0", "unsupported RSS version")
        return "rss2", exactly(root, "channel").findall("item")
    if root.tag == ATOM + "feed":
        return "atom", root.findall(ATOM + "entry")
    if root.tag == RDF + "RDF":
        return "rss1", root.findall(RSS1 + "item")
    raise FeedError("unsupported feed root")


def entry_fields(mode, node):
    if mode == "rss2":
        return plain(node, "title"), plain(node, "link"), plain(node, "pubDate")
    if mode == "rss1":
        return plain(node, RSS1 + "title"), plain(node, RSS1 + "link"), plain(node, DCTERMS + "issued")
    title = plain(node, ATOM + "title")
    links = [x.get("href") for x in node.findall(ATOM + "link")
             if x.get("rel", "alternate") == "alternate"]
    require(len(links) == 1 and links[0] is not None, "missing or ambiguous article link")
    # 'updated' is not a publication timestamp.
    return title, links[0], plain(node, ATOM + "published")


def parse(source_id, raw, received_ms):
    require(source_id in SOURCES, "unknown source")
    require(type(received_ms) is int and 0 < received_ms <= 253402300799999, "invalid receipt time")
    require(type(raw) is bytes and 0 < len(raw) <= MAX_BYTES, "invalid feed size")
    feed_url, category = SOURCES[source_id]
    try:
        content = raw.decode("utf-8-sig")
        require(not re.search(r"<!\s*(?:DOCTYPE|ENTITY)", content, re.I), "DTD/entity declarations forbidden")
        root = ET.fromstring(content)
    except (UnicodeError, ET.ParseError) as exc:
        raise FeedError("invalid UTF-8 XML") from exc
    mode, items = rss_items(root)
    require(0 < len(items) <= MAX_ITEMS, "empty or oversized item count")
    rejected = Counter()
    collected = {}
    conflicts = set()
    for node in items:
        try:
            title, url, published = entry_fields(mode, node)
            # Collapse normal whitespace, but refuse markup and controls.
            title = " ".join(title.split())
            require(0 < len(title) <= 240 and "<" not in title and ">" not in title
                    and all(ord(c) >= 32 and ord(c) != 127 for c in title), "invalid headline")
            link = article_url(url, feed_url)
            published_ms = timestamp(published)
            require(published_ms <= received_ms, "future publication")
            require(received_ms - published_ms <= LOOKBACK_MS, "outside 30-day observation window")
            identity = hashlib.sha256(link.encode("utf-8")).hexdigest()
            event = {"schema_version": 1, "producer": "travis", "source_id": source_id,
                     "source_event_id": identity, "revision": 1, "published_ms": published_ms,
                     "source_url": link, "headline": title,
                     "summary": "Publisher feed observation; article not fetched; impact unassessed.",
                     "category": category, "status": "active",
                     "impact": {symbol: {"direction": "unknown", "confidence_bps": 0}
                                for symbol in SYMBOLS}}
            if identity in conflicts:
                rejected["conflicting_duplicate"] += 1
            elif identity in collected:
                if collected[identity] == event:
                    rejected["exact_duplicate"] += 1
                else:
                    conflicts.add(identity)
                    del collected[identity]
                    rejected["conflicting_duplicate"] += 2
            else:
                collected[identity] = event
        except FeedError as exc:
            rejected[str(exc)] += 1
    ordered = sorted(collected.values(), key=lambda event: (-event["published_ms"],
                                                            event["source_event_id"]))
    return {"source_id": source_id, "feed_url": feed_url, "feed_format": mode,
            "feed_received_ms": received_ms, "feed_sha256": hashlib.sha256(raw).hexdigest(),
            "items_seen": len(items), "rejected": dict(sorted(rejected.items())),
            "truncated": len(ordered) > MAX_CANDIDATES,
            "publisher_timestamp_independently_verified": False,
            "impact_assessed": False, "research_only": True, "execution_authorized": False,
            "candidates": ordered[:MAX_CANDIDATES]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", choices=sorted(SOURCES), required=True)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--live", action="store_true")
    mode.add_argument("--fixture", help="explicit local UTF-8 XML test file")
    args = parser.parse_args()
    try:
        if args.live:
            raw, received = fetch(args.source)
        else:
            with open(args.fixture, "rb") as stream:
                raw = stream.read(MAX_BYTES + 1)
            received = time.time_ns() // 1000000
        result = parse(args.source, raw, received)
        result["mode"] = "live" if args.live else "fixture"
        print(json.dumps(result, ensure_ascii=True, indent=2))
    except (FeedError, OSError, http.client.HTTPException) as exc:
        # Never echo publisher payload or credentials; fixed reason only.
        if isinstance(exc, FeedError):
            reason = str(exc)
        else:
            reason = type(exc).__name__
        parser.exit(1, f"Feed rejected: {reason}\n")


if __name__ == "__main__":
    main()
