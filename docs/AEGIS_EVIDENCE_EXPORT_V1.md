# TRAVIS research-only AEGIS evidence exporter

The existing WebResearchCapability / OpenAIWebResearchService returns narrative
research and citation titles/URLs, not verified per-item publication times.
The market engine is independent. This new optional Python CLI does not change
either capability, register a new runtime action, or invoke the LLM.

`Tools/travis_aegis_export.py` accepts an explicitly supplied, reviewed JSON
file following the AEGIS Intelligence v7.6a event contract, and a 32-byte shared
random key stored in a private local file (owned directory 0700 / file 0600).
It writes an authenticated JSON envelope to stdout. Only the receiver performs
authoritative full validation, per-journal key/source pinning and time checks.
The sender checks the envelope input size, exact top-level fields, producer,
schema version and publication time. It does not certify publication or claim
that a publisher is authenticated.

Protocol: compact sorted ASCII JSON of version=1, key_id (first 32 lowercase
hex chars of SHA256(key)), issued_ms (UTC epoch milliseconds), event_b64
(standard Base64 of input bytes); authenticate with HMAC-SHA256 on domain
`TRAVIS-AEGIS-EVIDENCE-V1` plus NUL followed by those JSON bytes. Add
lowercase hex mac field. The secret never appears in the envelope.

This is a local, manually invoked development-only export. The symmetric key
identifies a key holder, not an independently verified sender or publisher.
No production key provisioning, permissions changes, live news polling,
automatic dispatch, external API calls, order or withdrawal privileges.

Synthetic tests (from Tools):
```sh
python3 -B -m unittest -v test_travis_aegis_export
```
For a full ephemeral cross-repository test use AEGIS
`intelligence_handoff_canary.py --exporter /path/to/Tools/travis_aegis_export.py`.
Do not use production files or credentials. Actual authenticated news delivery
will require a separate deployment and provenance policy review.
