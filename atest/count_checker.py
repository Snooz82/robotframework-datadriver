"""Verify the amount of tests DataDriver generated per suite.

Every data-driven suite declares how many tests it is expected to generate:

    *** Settings ***
    Metadata    Expected Test Count    12

PICT output differs between platforms (different random generators), so PICT
suites declare the model file and options instead. The checker runs ``pict``
itself and expects one test per generated row:

    Metadata    Expected Test Count    pict:my_model.pict /o:3

After a run, the ``output.xml`` is compared against these declarations.
A run (scenario) may override the expectation of single suites, because the
amount of generated tests depends on the command line options of that run.

Can be used standalone:

    python count_checker.py path/to/output.xml
"""

from __future__ import annotations

import shlex
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

from robot.api import ExecutionResult, TestSuiteBuilder

METADATA_KEY = "Expected Test Count"
ATEST_DIR = Path(__file__).resolve().parent


@dataclass
class SuiteResult:
    source: str
    expected: int | None
    actual: int
    passed: int
    failed: int
    skipped: int
    known_issue: str = ""

    @property
    def count_matches(self) -> bool:
        return self.expected is not None and self.expected == self.actual

    @property
    def ok(self) -> bool:
        return self.count_matches or bool(self.known_issue and self.expected is not None)

    @property
    def mark(self) -> str:
        if self.known_issue:
            return "XPASS" if self.count_matches else "XFAIL"
        return "OK" if self.count_matches else "FAIL"


@dataclass
class CheckReport:
    suites: list[SuiteResult] = field(default_factory=list)
    missing: list[tuple[str, int | None]] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.errors and not self.missing and all(s.ok for s in self.suites)


def rel(source: str | Path) -> str:
    path = Path(source).resolve()
    try:
        return path.relative_to(ATEST_DIR).as_posix()
    except ValueError:
        return path.as_posix()


def _count_pict_rows(suite, spec: str) -> int | None:
    model, *options = shlex.split(spec, posix=False)
    model_file = Path(suite.source).parent / model
    if not model_file.is_file():
        return None
    proc = subprocess.run(
        ["pict", str(model_file), *options],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    if proc.returncode != 0:
        return None
    rows = [line for line in proc.stdout.splitlines() if line.strip()]
    return max(len(rows) - 1, 0)  # first row is the header


def _expected_from_metadata(suite) -> int | None:
    for key, value in suite.metadata.items():
        if key.lower() == METADATA_KEY.lower():
            value = str(value).strip()
            if value.lower().startswith("pict:"):
                return _count_pict_rows(suite, value[5:].strip())
            try:
                return int(value)
            except ValueError:
                return None
    return None


def _file_suites(suite):
    if suite.source and Path(suite.source).is_file():
        yield suite
    for child in suite.suites:
        yield from _file_suites(child)


def expected_suites(
    sources: list[str],
    include: list[str] | None = None,
    exclude: list[str] | None = None,
) -> dict[str, int | None]:
    """Statically parse the sources and return all suites that should be executed.

    RF filters by tags before DataDriver runs, so the filter is applied to the
    template test. Suites whose template is filtered out are not expected.
    """
    builder = TestSuiteBuilder(included_extensions=("robot",))
    suite = builder.build(*[str(ATEST_DIR / s) for s in sources])
    suite.configure(include_tags=include or None, exclude_tags=exclude or None)
    return {
        rel(s.source): _expected_from_metadata(s) for s in _file_suites(suite) if s.tests
    }


def check_output(
    output_xml: str | Path,
    overrides: dict[str, int] | None = None,
    must_exist: dict[str, int | None] | None = None,
    known_issues: dict[str, str] | None = None,
) -> CheckReport:
    overrides = {k.replace("\\", "/"): v for k, v in (overrides or {}).items()}
    report = CheckReport()
    result = ExecutionResult(str(output_xml))
    seen = set()
    for suite in _file_suites(result.suite):
        source = rel(suite.source)
        seen.add(source)
        expected = overrides.get(source, _expected_from_metadata(suite))
        stats = suite.statistics
        report.suites.append(
            SuiteResult(
                source, expected, len(suite.tests), stats.passed, stats.failed, stats.skipped,
                (known_issues or {}).get(source, ""),
            )  # fmt: skip
        )
        if expected is None:
            report.errors.append(
                f"{source}: no expectation. Add 'Metadata    {METADATA_KEY}    <n>' to the suite."
            )
    for source, expected in (must_exist or {}).items():
        expected = overrides.get(source, expected)
        if source not in seen and expected != 0:
            report.missing.append((source, expected))
    for source in overrides:
        if source not in seen and source not in (must_exist or {}) and overrides[source] != 0:
            report.missing.append((source, overrides[source]))
    return report


def format_report(report: CheckReport, title: str = "") -> str:
    lines = []
    if title:
        lines.append(f"== Test count check: {title}")
    width = max([len(s.source) for s in report.suites] + [10])
    for s in sorted(report.suites, key=lambda s: s.source):
        exp = "?" if s.expected is None else str(s.expected)
        lines.append(
            f"  {s.mark:<5} {s.source:<{width}}  expected {exp:>5}  actual {s.actual:>5}"
            f"  (pass {s.passed}, fail {s.failed}, skip {s.skipped})"
        )
        if s.known_issue:
            lines.append(f"        known issue: {s.known_issue}")
    for source, expected in report.missing:
        lines.append(f"  FAIL  {source:<{width}}  expected {expected!s:>5}  actual  none (suite not in output)")
    lines.extend(f"  ERROR {e}" for e in report.errors)
    failed = sum(1 for s in report.suites if not s.count_matches and not s.known_issue)
    failed += len(report.missing)
    lines.append(f"  -> {len(report.suites)} suites checked, {failed} count mismatches, {len(report.errors)} errors")
    return "\n".join(lines)


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print(__doc__)
        return 2
    report = check_output(argv[0])
    print(format_report(report, argv[0]))
    return 0 if report.ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
