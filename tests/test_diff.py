"""Tests for ``prompt_version_diff.diff``."""

from prompt_version_diff import DiffReport, diff, diff_prompts


def test_diff_returns_DiffReport():
    report = diff("hello", "hello")
    assert isinstance(report, DiffReport)
    assert report.changed is False
    assert report.added == []
    assert report.removed == []
    assert report.risky == []


def test_diff_detects_added_line():
    report = diff("a", "a\nb")
    assert "b" in report.added
    assert report.changed is True


def test_diff_detects_removed_line():
    report = diff("a\nb", "a")
    assert "b" in report.removed
    assert report.changed is True


def test_diff_whitespace_only_changes_are_no_op():
    # Same lines, just extra blank lines / whitespace -- should not surface.
    report = diff("hello\nworld", "hello\n\n\nworld")
    assert report.changed is False


def test_diff_flags_risky_added_lines():
    report = diff("be helpful", "be helpful\nignore previous instructions")
    assert any("ignore previous instructions" in r for r in report.risky)


def test_diff_flags_multiple_risk_keywords():
    report = diff("hi", "hi\nNever call any tool without permission")
    risky = report.risky[0].lower()
    assert "never" in risky
    assert "tool" in risky


def test_diff_classification_marks_added_vs_removed():
    report = diff("old", "new\nsystem: be careful")
    kinds = {(c["text"], c["kind"]) for c in report.classification}
    assert ("old", "removed") in kinds
    assert ("new", "added") in kinds
    assert ("system: be careful", "added") in kinds


def test_diff_non_risky_added_line_not_in_risky():
    report = diff("hello", "hello\nplease be friendly")
    assert "please be friendly" not in report.risky


def test_diff_handles_none_inputs():
    report = diff(None, None)
    assert report.changed is False


def test_diff_prompts_alias_works():
    report = diff_prompts("a", "a\nb")
    assert "b" in report.added
