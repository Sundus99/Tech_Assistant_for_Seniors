"""Tests for pytest result summary tooling."""

from __future__ import annotations

from pathlib import Path

from scripts.summarize_tests import (
    parse_coverage_percent,
    parse_pytest_summary,
    summarize,
)


def test_parse_pytest_summary_counts_statuses() -> None:
    text = "=================== 75 passed, 5 skipped, 1 warning in 0.89s ==================="
    assert parse_pytest_summary(text) == {
        "passed": 75,
        "failed": 0,
        "skipped": 5,
        "errors": 0,
    }


def test_parse_pytest_summary_counts_failures_and_errors() -> None:
    text = "FAILED tests/a.py::test_a - boom\n===== 2 failed, 3 passed, 1 error in 1.2s ====="
    assert parse_pytest_summary(text)["failed"] == 2
    assert parse_pytest_summary(text)["errors"] == 1


def test_only_final_summary_counts(tmp_path):
    log = "E   expected 34 failed\n==== \x1b[32m2 passed\x1b[0m in 1s ===="
    report = summarize(log, tmp_path / "missing.xml")
    assert report["green"]
    assert report["total_reported"] == 2


def test_no_successful_execution_is_not_green(tmp_path):
    for log in ("", "5 skipped", "no tests ran", "2 passed\nInterrupted"):
        assert not summarize(log, tmp_path / "missing.xml")["green"]


def test_parse_coverage_percent(tmp_path: Path) -> None:
    coverage = tmp_path / "coverage.xml"
    coverage.write_text('<coverage line-rate="0.9402"></coverage>')
    assert parse_coverage_percent(coverage) == 94.02


def test_summarize_marks_red_when_failures_exist(tmp_path: Path) -> None:
    coverage = tmp_path / "coverage.xml"
    coverage.write_text('<coverage line-rate="0.5"></coverage>')
    report = summarize("1 failed, 2 passed", coverage)
    assert report["green"] is False
    assert report["coverage_percent"] == 50.0
