"""Opt-in checks that go beyond a record's shape. `import vcr_core` never loads this module."""

import json
from pathlib import Path
from typing import Any

from vcr_core.vcr import sha256_file, sha256_hex


def record_digest(record: dict[str, Any]) -> str:
    """Digest of a whole record, independent of key order and whitespace.

    `validate_base` checks a record's shape, so a renamed check or edited result still passes.
    Keep this digest somewhere the record's editor cannot reach, then compare it to detect any
    edit. It is not a signature: whoever can replace both the record and the digest goes unseen.
    """
    canonical = json.dumps(record, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return sha256_hex(canonical.encode("ascii"))


def subject_matches(record: dict[str, Any], artifact: str | Path, *, index: int = 0) -> bool:
    """Whether a subject's recorded digest is the digest of the file at `artifact`.

    A missing file raises FileNotFoundError rather than returning False. The record's own
    subject name is never used as a path.
    """
    recorded = record["subject"][index]["digest"]["sha256"]
    return bool(recorded == sha256_file(artifact))
