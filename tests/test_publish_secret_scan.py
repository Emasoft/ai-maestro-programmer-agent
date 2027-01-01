#!/usr/bin/env python3
"""The publish pipeline must scan for secrets, fail closed, and do it before any push."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import publish  # noqa: E402

PUBLISH_SRC = Path(publish.__file__).read_text(encoding="utf-8")


def _fake_gitleaks(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, exit_code: int) -> None:
    """Make a stand-in gitleaks, exiting with `exit_code`, the only program on PATH."""
    exe = tmp_path / "gitleaks"
    exe.write_text(f"#!/bin/sh\nexit {exit_code}\n", encoding="utf-8")
    exe.chmod(0o755)
    monkeypatch.setenv("PATH", str(tmp_path))


def test_missing_scanner_stops_the_release(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """No gitleaks on PATH => exit 1, never a silent pass."""
    monkeypatch.setenv("PATH", str(tmp_path))
    with pytest.raises(SystemExit) as exc:
        publish.secret_scan_step(tmp_path)
    assert exc.value.code == 1


def test_found_leak_stops_the_release(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A non-zero gitleaks exit stops the pipeline with that exit code."""
    _fake_gitleaks(tmp_path, monkeypatch, 3)
    with pytest.raises(SystemExit) as exc:
        publish.secret_scan_step(tmp_path)
    assert exc.value.code == 3


def test_no_leak_passes_and_output_is_redacted(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A scan with no findings returns normally, and the command redacts any match."""
    calls: list[list[str]] = []

    def record(cmd: list[str], cwd: Path) -> subprocess.CompletedProcess[str]:
        calls.append(cmd)
        return subprocess.CompletedProcess(cmd, 0, "", "")

    _fake_gitleaks(tmp_path, monkeypatch, 0)
    monkeypatch.setattr(publish, "run", record)
    publish.secret_scan_step(tmp_path)
    assert calls == [["gitleaks", "git", str(tmp_path), "--redact", "--no-banner"]]


def test_scan_runs_before_the_tag_and_the_push() -> None:
    """main() calls the scan before the tag and push steps."""
    main_src = PUBLISH_SRC[PUBLISH_SRC.index("def main()") :]
    scan = main_src.index("secret_scan_step(git_root)")
    assert scan < main_src.index("Step 12: Create annotated tag")
    assert scan < main_src.index("Step 13: Push commit")
