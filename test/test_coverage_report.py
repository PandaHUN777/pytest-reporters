"""Integration tests for the terminal coverage report."""

import re

import pytest

pytest_plugins = ("pytester",)


@pytest.mark.parametrize("extra_module", [False, True])
def test_report_names_each_covered_file(pytester: pytest.Pytester, monkeypatch: pytest.MonkeyPatch, extra_module: bool) -> None:
    """Only the summary uses 'All files', including for a one-file package."""
    package = pytester.path / "calc"
    package.mkdir()
    (package / "__init__.py").write_text("value = 1\n", encoding="utf-8")
    if extra_module:
        (package / "other.py").write_text("other = 2\n", encoding="utf-8")
    pytester.makepyfile(test_calc="from calc import value\n\ndef test_value():\n    assert value == 1")
    monkeypatch.setenv("PYTEST_DISABLE_PLUGIN_AUTOLOAD", "1")
    monkeypatch.setenv("COVERAGE_FILE", str(pytester.path / ".coverage"))
    result = pytester.runpytest_subprocess(
        "-q", "-p", "pytest_cov", "-p", "better_coverage.plugin", "--cov=calc", "--cov-report="
    )
    result.assert_outcomes(passed=1)
    output = re.sub(r"\x1b\[[0-9;]*m", "", result.stdout.str())
    row_names = [line.split("|", 1)[0].strip() for line in output.splitlines() if " | " in line]
    assert row_names == ["File", "All files", "__init__.py"] + (["other.py"] if extra_module else [])
