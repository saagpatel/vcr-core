"""Comparing a record with the real artifact, and exposing later edits."""

import json
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest

from vcr_core import Verdict, build_record, sha256_file, validate_base
from vcr_core.verify import record_digest, subject_matches


def _record(**overrides: Any) -> dict[str, Any]:
    fields: dict[str, Any] = {
        "subject_kind": "artifact",
        "subject_name": "artifact.txt",
        "subject_digest": "sha256:" + "a" * 64,
        "subject_media_type": "text/plain",
        "check_id": "lines/one",
        "check_category": "quality",
        "check_version": "1.0.0",
        "verdict": Verdict(result="pass"),
        "evidence_grade": "A",
        "evidence_digest": "sha256:" + "c" * 64,
        "ran_at": "2026-12-24T00:00:00Z",
        "runner": "synthetic@1",
    }
    fields.update(overrides)
    return build_record(**fields)


def test_subject_matches_reads_the_real_file(tmp_path: Path) -> None:
    artifact = tmp_path / "artifact.txt"
    artifact.write_bytes(b"one line\n")
    record = _record(subject_digest=sha256_file(artifact), subject_name="elsewhere.txt")
    assert subject_matches(record, artifact)
    artifact.write_bytes(b"one lime\n")
    assert not subject_matches(record, artifact)
    assert not subject_matches(_record(), artifact)
    artifact.unlink()
    with pytest.raises(FileNotFoundError):
        subject_matches(record, artifact)


def test_record_digest_exposes_edits_that_base_validation_accepts() -> None:
    record = _record()
    digest = record_digest(record)
    reordered = json.loads(json.dumps(dict(reversed(record.items())), indent=4))
    assert record_digest(reordered) == digest
    for edit in ({"check_id": "probe/renamed"}, {"verdict": Verdict(result="fail")}):
        altered = _record(**edit)
        validate_base(altered)
        assert record_digest(altered) != digest


def test_core_import_does_not_load_this_module() -> None:
    code = "import sys, vcr_core; sys.exit('vcr_core.verify' in sys.modules)"
    subprocess.run([sys.executable, "-c", code], check=True)
