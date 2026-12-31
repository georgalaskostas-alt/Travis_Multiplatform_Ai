#!/usr/bin/env python3
"""Explicit local export of reviewed TRAVIS research evidence, not trading advice."""
import argparse
import base64
import hashlib
import hmac
import json
import os
from pathlib import Path
import stat
import time

MAX_EVENT = 16384
MAX_MS = 253402300799999
DOMAIN = b"TRAVIS-AEGIS-EVIDENCE-V1\x00"
FIELDS = {"schema_version", "producer", "source_id", "source_event_id", "revision",
          "published_ms", "source_url", "headline", "summary", "category", "status", "impact"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "duplicate JSON key")
        result[key] = value
    return result


def nonfinite(_value):
    raise ValueError("nonfinite JSON value")


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
                      allow_nan=False).encode("ascii")


def load_key(path):
    path = Path(path).expanduser()
    parent = path.parent.resolve(strict=True)
    metadata = parent.stat()
    require(stat.S_ISDIR(metadata.st_mode) and metadata.st_uid == os.getuid()
            and stat.S_IMODE(metadata.st_mode) == 0o700, "key directory must be owned mode 0700")
    fd = os.open(parent / path.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as f:
        metadata = os.fstat(f.fileno())
        require(stat.S_ISREG(metadata.st_mode) and metadata.st_uid == os.getuid()
                and stat.S_IMODE(metadata.st_mode) == 0o600 and metadata.st_nlink == 1,
                "key must be an owned mode 0600 regular file without hard links")
        key = f.read(33)
    require(len(key) == 32, "key must contain 32 random bytes")
    return key


def export_event(raw, key):
    """Authenticate explicit input bytes; AEGIS performs authoritative validation."""
    require(type(raw) is bytes and 0 < len(raw) <= MAX_EVENT, "invalid event size")
    require(type(key) is bytes and len(key) == 32, "invalid key")
    try:
        event = json.loads(raw.decode("utf-8"), object_pairs_hook=unique,
                           parse_constant=nonfinite)
    except (ValueError, UnicodeError, RecursionError) as exc:
        raise ValueError("invalid event JSON") from exc
    require(type(event) is dict and event.keys() == FIELDS, "invalid event fields")
    require(type(event["schema_version"]) is int and event["schema_version"] == 1
            and event["producer"] == "travis", "invalid producer contract")
    issued = time.time_ns() // 1000000
    require(type(event["published_ms"]) is int and 1 <= event["published_ms"] <= issued <= MAX_MS,
            "publication timestamp required and must not be in the future")
    body = {"version": 1, "key_id": hashlib.sha256(key).hexdigest()[:32],
            "issued_ms": issued, "event_b64": base64.b64encode(raw).decode("ascii")}
    return dict(body, mac=hmac.new(key, DOMAIN + canonical(body), hashlib.sha256).hexdigest())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--key", required=True, help="private 32-byte demo/provisioned key file")
    parser.add_argument("--event", required=True, help="explicit reviewed event JSON file")
    args = parser.parse_args()
    try:
        key = load_key(args.key)
        with open(args.event, "rb") as source:
            result = export_event(source.read(MAX_EVENT + 1), key)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"Export rejected: {exc}\n")
    print(canonical(result).decode("ascii"))


if __name__ == "__main__":
    main()
