"""Synthetic exporter fixtures. No production key, service or network."""
import hashlib
import hmac
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import travis_aegis_export as producer

T = 1800000000000
KEY = bytes(range(32))  # PUBLIC TEST VECTOR ONLY


def event(**changes):
    obj = {"schema_version": 1, "producer": "travis", "source_id": "sample-feed",
           "source_event_id": "demo", "revision": 1, "published_ms": T - 1000,
           "source_url": "https://example.invalid/demo", "headline": "Synthetic",
           "summary": "Test only", "category": "macro", "status": "active",
           "impact": {"BTCUSDT": {"direction": "unknown", "confidence_bps": 0}}}
    obj.update(changes)
    return json.dumps(obj).encode()


class ExportTests(unittest.TestCase):
    def make(self, raw=None):
        with patch.object(producer.time, "time_ns", return_value=T * 1000000):
            return producer.export_event(event() if raw is None else raw, KEY)

    def test_reference_mac_and_key_id(self):
        obj = self.make()
        mac = obj.pop("mac")
        expected = hmac.new(KEY, b"TRAVIS-AEGIS-EVIDENCE-V1\x00" +
                            json.dumps(obj, sort_keys=True, separators=(",", ":")).encode(),
                            hashlib.sha256).hexdigest()
        self.assertEqual(mac, expected)
        self.assertEqual(obj["key_id"], hashlib.sha256(KEY).hexdigest()[:32])

    def test_explicit_bytes_roundtrip(self):
        import base64
        raw = event(headline="Δοκιμή")
        self.assertEqual(base64.b64decode(self.make(raw)["event_b64"]), raw)

    def test_invalid_input(self):
        for raw in (event(published_ms=T + 1), event(published_ms=True), event(producer="other"),
                    event(schema_version=True), event(order="BUY"), b"{}", b" " * 16385,
                    b'{"a":1,"a":2}'):
            with self.assertRaises(ValueError):
                self.make(raw)

    def test_key_file_permissions(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "key"
            path.write_bytes(KEY)
            path.chmod(0o600)
            self.assertEqual(producer.load_key(path), KEY)
            path.chmod(0o644)
            with self.assertRaises(ValueError):
                producer.load_key(path)


if __name__ == "__main__":
    unittest.main()
