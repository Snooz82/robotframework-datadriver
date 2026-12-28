"""Acceptance test runner for DataDriver.

Runs the acceptance tests and verifies, that every data-driven suite generated
the expected amount of tests (see ``count_checker.py``).

Runs:
  main        all suites in TestCases/ (except tags in MAIN_EXCLUDES)
  scenarios   suites tagged ``scenario`` that need special command line options
              (e.g. --variable DYNAMICTEST, --include, --prerunmodifier).
              Each scenario declares its own expected test counts.

Usage:
  invoke atest                       # main run + all scenarios with robot
  invoke atest --pabot               # main run with pabot --testlevelsplit
  invoke atest --only main           # only selected runs (main or scenario names)
  invoke atest --list                # list scenarios

Exit code is 0 only if all runs passed and all test counts match.
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

from count_checker import check_output, expected_suites, format_report

ATEST_DIR = Path(__file__).resolve().parent
MAIN_SOURCES = ["."]
MAIN_EXCLUDES = ["performance", "failing", "filtered", "scenario"]
PABOT_EXCLUDES = ["nopabot"]
COMMON_ARGS = ["--listener", "RobotStackTracer", "--loglevel", "TRACE:INFO", "--extension", "robot"]

SCEN = "TestCases/Scenarios"

PABOT_KNOWN_ISSUES: dict[str, str] = {}


@dataclass
class Step:
    """One robot/rebot execution of a scenario."""

    args: list[str]
    sources: list[str]
    expected: dict[str, int]
    expected_failed: int = 0
    rebot: bool = False
    pabot: bool = False
    """Run with pabot --testlevelsplit --pabotlib instead of robot."""
    min_pabot_queues: int = 0
    """Tests must be spread over at least this many pabot queue items (tag pabot-queue:<n>)."""
    expected_errors: list[str] = field(default_factory=list)
    """Texts that must be contained in the execution errors of the output (e.g. listener errors)."""
    expected_setup_failure: str = ""
    """Text that must appear in the failed suite setup message."""


@dataclass
class Scenario:
    name: str
    doc: str
    steps: list[Step] = field(default_factory=list)
    known_issue: str = ""
    """If set, the scenario is expected to fail (XFAIL) and does not fail the run."""


def _s(path: str) -> str:
    return f"{SCEN}/{path}"


SCENARIOS: list[Scenario] = [
    Scenario(
        "dynamictest",
        "${DYNAMICTEST} selects exactly one generated test by 'suite name.test name'",
        [
            Step(
                ["--variable", "DYNAMICTEST:Dynamic Tests.Select Test 3"],
                [_s("dynamic_tests.robot")],
                {_s("dynamic_tests.robot"): 1},
            )
        ],
    ),
    Scenario(
        "dynamictests",
        "${DYNAMICTESTS} selects a pipe separated list of generated tests",
        [
            Step(
                [
                    "--variable",
                    "DYNAMICTESTS:Dynamic Tests.Select Test 1|Dynamic Tests.Select Test 4"
                    "|Dynamic Tests.Select Test \\| Pipe",
                ],
                [_s("dynamic_tests.robot")],
                {_s("dynamic_tests.robot"): 3},
            )
        ],
    ),
    Scenario(
        "dynamictests_unknown",
        "${DYNAMICTESTS} with names that do not exist generates no test",
        [
            Step(
                ["--variable", "DYNAMICTESTS:Dynamic Tests.Does Not Exist", "--runemptysuite"],
                [_s("dynamic_tests.robot")],
                {_s("dynamic_tests.robot"): 0},
            )
        ],
    ),
    Scenario(
        "cli_include",
        "robot --include filters generated tests by the tags of the data file",
        [
            Step(
                ["--include", "smoke"],
                [_s("cli_tag_filter.robot")],
                {_s("cli_tag_filter.robot"): 3},
            )
        ],
    ),
    Scenario(
        "cli_exclude",
        "robot --exclude filters generated tests by the tags of the data file",
        [
            Step(
                ["--exclude", "slow"],
                [_s("cli_tag_filter.robot")],
                {_s("cli_tag_filter.robot"): 5},
            )
        ],
    ),
    Scenario(
        "cli_include_exclude",
        "robot --include and --exclude combined",
        [
            Step(
                ["--include", "smokeORregression", "--exclude", "slow"],
                [_s("cli_tag_filter.robot")],
                {_s("cli_tag_filter.robot"): 3},
            )
        ],
    ),
    Scenario(
        "library_filter_overrides_cli",
        "include= of the library import is used instead of robot --include",
        [
            Step(
                ["--include", "smoke"],
                [_s("library_tag_filter_overrides_cli.robot")],
                {_s("library_tag_filter_overrides_cli.robot"): 3},
            )
        ],
    ),
    Scenario(
        "tasks",
        "DataDriver generates tasks in RPA mode (robot --rpa)",
        [Step(["--rpa"], [_s("tasks.robot")], {_s("tasks.robot"): 3})],
    ),
    Scenario(
        "rerunfailed_pabot",
        "DataDriver.rerunfailed with pabot --testlevelsplit still distributes the failed tests",
        [
            Step(
                ["--output", "original.xml"],
                [_s("rerun_failed.robot")],
                {_s("rerun_failed.robot"): 10},
                expected_failed=3,
            ),
            Step(
                [
                    "--prerunmodifier",
                    "DataDriver.rerunfailed;{outputdir}/original.xml",
                    "--variable",
                    "FIXED:True",
                    "--output",
                    "rerun.xml",
                ],
                [_s("rerun_failed.robot")],
                {_s("rerun_failed.robot"): 3},
                pabot=True,
                min_pabot_queues=2,
            ),
        ],
    ),
    Scenario(
        "startup_failure",
        "A DataDriver start error fails the suite setup before the template can run",
        [
            Step(
                ["--variable", f"CONFIG:{config}", "--output", f"{case}.xml"],
                [_s("startup_failure.robot")],
                {_s("startup_failure.robot"): 1},
                expected_failed=1,
                expected_setup_failure=message,
            )
            for case, config, message in [
                ("missing_keyword", "Missing Config", "No keyword with name 'Missing Config' found"),
                ("failing_keyword", "Fail Config", "Invalid value for ${topping}"),
                ("missing_file", "", "missing.csv but file does not exist"),
            ]
        ],
    ),
    Scenario(
        "optimize_pabot_override",
        "${DATADRIVER_OPTIMIZE_PABOT} overrides optimize_pabot of the Library import",
        [
            # import says Equal (2 queue items with 2 processes), Atomic: 1 item per test
            Step(
                ["--variable", "DATADRIVER_OPTIMIZE_PABOT:atomic", "--output", "atomic.xml"],
                [_s("optimize_pabot_override.robot")],
                {_s("optimize_pabot_override.robot"): 6},
                pabot=True,
                min_pabot_queues=6,
            ),
            # invalid value: DataDriver fails the suite setup
            Step(
                ["--variable", "DATADRIVER_OPTIMIZE_PABOT:Binery", "--output", "invalid.xml"],
                [_s("optimize_pabot_override.robot")],
                {_s("optimize_pabot_override.robot"): 1},
                expected_failed=1,
                pabot=True,
                expected_errors=["Invalid value 'Binery' of ${DATADRIVER_OPTIMIZE_PABOT}"],
            ),
            # an invalid value also fails a run without pabot
            Step(
                ["--variable", "DATADRIVER_OPTIMIZE_PABOT:", "--output", "invalid_robot.xml"],
                [_s("optimize_pabot_override.robot")],
                {_s("optimize_pabot_override.robot"): 1},
                expected_failed=1,
                expected_errors=["Invalid value '' of ${DATADRIVER_OPTIMIZE_PABOT}"],
            ),
        ],
    ),
    Scenario(
        "rerunfailed",
        "DataDriver.rerunfailed prerunmodifier re-executes only failed generated tests",
        [
            Step(
                ["--output", "original.xml"],
                [_s("rerun_failed.robot")],
                {_s("rerun_failed.robot"): 10},
                expected_failed=3,
            ),
            Step(
                [
                    "--prerunmodifier",
                    "DataDriver.rerunfailed;{outputdir}/original.xml",
                    "--variable",
                    "FIXED:True",
                    "--output",
                    "rerun.xml",
                ],
                [_s("rerun_failed.robot")],
                {_s("rerun_failed.robot"): 3},
            ),
            Step(
                ["--merge", "--output", "merged.xml", "{outputdir}/original.xml", "{outputdir}/rerun.xml"],
                [],
                {_s("rerun_failed.robot"): 10},
                rebot=True,
            ),
        ],
    ),
    Scenario(
        "rerunfailed_same_name",
        "DataDriver.rerunfailed does not re-run passed tests of suites with the same name",
        [
            Step(
                ["--output", "original.xml"],
                [_s("rerun_same_name")],
                {
                    _s("rerun_same_name/first/dd.robot"): 2,
                    _s("rerun_same_name/first/plain.robot"): 2,
                    _s("rerun_same_name/second/dd.robot"): 2,
                    _s("rerun_same_name/second/plain.robot"): 2,
                },
                expected_failed=2,
            ),
            Step(
                [
                    "--prerunmodifier",
                    "DataDriver.rerunfailed;{outputdir}/original.xml",
                    "--variable",
                    "FIXED:True",
                    "--output",
                    "rerun.xml",
                ],
                [_s("rerun_same_name")],
                {
                    _s("rerun_same_name/first/dd.robot"): 1,
                    _s("rerun_same_name/first/plain.robot"): 1,
                    _s("rerun_same_name/second/dd.robot"): 0,
                    _s("rerun_same_name/second/plain.robot"): 0,
                },
            ),
        ],
    ),
    Scenario(
        "rerunfailed_other_sources",
        "DataDriver.rerunfailed works if the re-run has other sources (other top suite name)",
        [
            Step(
                ["--output", "folder.xml"],
                [_s("rerun_same_name")],
                {_s("rerun_same_name/first/dd.robot"): 2, _s("rerun_same_name/second/dd.robot"): 2},
                expected_failed=2,
            ),
            # fewer sources: top suite 'First' instead of 'Rerun Same Name'
            Step(
                [
                    "--prerunmodifier",
                    "DataDriver.rerunfailed;{outputdir}/folder.xml",
                    "--variable",
                    "FIXED:True",
                    "--output",
                    "rerun_first.xml",
                ],
                [_s("rerun_same_name/first")],
                {_s("rerun_same_name/first/dd.robot"): 1, _s("rerun_same_name/first/plain.robot"): 1},
            ),
            Step(
                ["--output", "first.xml"],
                [_s("rerun_same_name/first")],
                {_s("rerun_same_name/first/dd.robot"): 2, _s("rerun_same_name/first/plain.robot"): 2},
                expected_failed=2,
            ),
            # more sources: top suite 'Rerun Same Name' instead of 'First'
            Step(
                [
                    "--prerunmodifier",
                    "DataDriver.rerunfailed;{outputdir}/first.xml",
                    "--variable",
                    "FIXED:True",
                    "--output",
                    "rerun_folder.xml",
                ],
                [_s("rerun_same_name")],
                {
                    _s("rerun_same_name/first/dd.robot"): 1,
                    _s("rerun_same_name/first/plain.robot"): 1,
                    _s("rerun_same_name/second/dd.robot"): 0,
                    _s("rerun_same_name/second/plain.robot"): 0,
                },
            ),
        ],
    ),
]




def main_known_issues(pabot: bool) -> dict[str, str]:
    """Known issues of the main run for the installed Robot Framework (and pabot mode)."""
    issues = dict(PABOT_KNOWN_ISSUES) if pabot else {}
    return issues




def _fmt(values: list[str], outputdir: Path) -> list[str]:
    return [v.replace("{outputdir}", outputdir.as_posix()) for v in values]


def _exclude_args(tags: list[str]) -> list[str]:
    return ["--exclude", "OR".join(tags)] if tags else []


def _output_of(args: list[str], outputdir: Path) -> Path:
    if "--output" in args:
        return outputdir / args[args.index("--output") + 1]
    return outputdir / "output.xml"


def run_command(cmd: list[str], verbose: bool) -> int:
    print("  $ " + " ".join(f'"{c}"' if " " in c else c for c in cmd), flush=True)
    start = time.time()
    proc = subprocess.run(
        cmd,
        cwd=ATEST_DIR,
        stdout=None if verbose else subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    if not verbose and proc.stdout:
        tail = [line for line in proc.stdout.splitlines() if line.strip()][-6:]
        print("\n".join(f"    | {line}" for line in tail))
    print(f"    rc={proc.returncode} ({time.time() - start:.1f}s)", flush=True)
    return proc.returncode


def _source_files() -> set[Path]:
    """Files below TestCases/, to detect files a run leaves behind."""
    ignored = {"__pycache__", ".DS_Store"}
    return {
        path
        for path in (ATEST_DIR / "TestCases").rglob("*")
        if path.is_file() and not ignored.intersection(path.parts)
    }


def run_main(args, outroot: Path) -> bool:
    outputdir = outroot / ("main_pabot" if args.pabot else "main")
    shutil.rmtree(outputdir, ignore_errors=True)
    excludes = MAIN_EXCLUDES + (PABOT_EXCLUDES if args.pabot else [])
    if args.pabot:
        cmd = [
            sys.executable, "-m", "pabot.pabot",
            "--testlevelsplit", "--pabotlib", "--processes", str(args.processes),
        ]  # fmt: skip
    else:
        cmd = [sys.executable, "-m", "robot"]
    cmd += ["-d", str(outputdir), *COMMON_ARGS, *_exclude_args(excludes)]
    if not args.verbose:
        cmd += ["--console", "dotted"]
    cmd += MAIN_SOURCES
    print(f"\n### main ({'pabot' if args.pabot else 'robot'})")
    files_before = _source_files()
    rc = run_command(cmd, args.verbose)
    left_behind = sorted(_source_files() - files_before)
    output = outputdir / "output.xml"
    if not output.is_file():
        print(f"  FAIL no output file {output}")
        return False
    report = check_output(
        output,
        must_exist=expected_suites(MAIN_SOURCES, exclude=excludes),
        known_issues=main_known_issues(args.pabot),
    )
    print(format_report(report, "main"))
    unexpected = [s for s in report.suites if s.failed and not s.known_issue]
    for suite in unexpected:
        print(f"  FAIL {suite.source}: {suite.failed} failed test(s)")
    if rc != 0 and not unexpected:
        print(f"  robot returned rc={rc}, all failures are in suites with known issues")
    for path in left_behind:
        print(f"  FAIL the run left a file behind: {path.relative_to(ATEST_DIR).as_posix()}")
    if left_behind:
        return False
    if rc >= 250:  # noqa: PLR2004 - robot/pabot framework error, not failing tests
        print(f"  FAIL robot returned rc={rc} (execution error)")
        return False
    return not unexpected and report.ok


def _pabot_queues(output: Path) -> set[str]:
    from robot.api import ExecutionResult

    queues = set()
    for test in ExecutionResult(str(output)).suite.all_tests:
        queues.update(str(tag) for tag in test.tags if str(tag).startswith("pabot-queue:"))
    return queues


def _execution_errors(output: Path) -> list[str]:
    from robot.api import ExecutionResult

    return [message.message for message in ExecutionResult(str(output)).errors.messages]


def run_scenario(scenario: Scenario, args, outroot: Path) -> bool:
    outputdir = outroot / f"scenario_{scenario.name}"
    shutil.rmtree(outputdir, ignore_errors=True)
    print(f"\n### scenario {scenario.name}: {scenario.doc}")
    ok = True
    for index, step in enumerate(scenario.steps, start=1):
        step_args = _fmt(step.args, outputdir)
        if step.rebot:
            cmd = [sys.executable, "-m", "robot.rebot", "-d", str(outputdir), *step_args]
        elif step.pabot:
            cmd = [
                sys.executable, "-m", "pabot.pabot", "--testlevelsplit", "--pabotlib",
                "--processes", "2", "-d", str(outputdir), *COMMON_ARGS, *step_args, *step.sources,
            ]  # fmt: skip
        else:
            console = [] if args.verbose else ["--console", "dotted"]
            cmd = [
                sys.executable, "-m", "robot", "-d", str(outputdir), *COMMON_ARGS, *console,
                *step_args, *step.sources,
            ]  # fmt: skip
        rc = run_command(cmd, args.verbose)
        output = _output_of(step_args, outputdir)
        if not output.is_file():
            print(f"  FAIL step {index}: no output file {output}")
            ok = False
            break
        report = check_output(output, overrides=step.expected)
        print(format_report(report, f"{scenario.name} step {index}"))
        failed = sum(s.failed for s in report.suites)
        if failed != step.expected_failed:
            print(f"  FAIL step {index}: expected {step.expected_failed} failed tests, got {failed}")
            ok = False
        if not step.rebot and rc != step.expected_failed:
            print(f"  FAIL step {index}: expected rc={step.expected_failed}, got rc={rc}")
            ok = False
        if step.expected_setup_failure:
            from robot.api import ExecutionResult

            setup = ExecutionResult(str(output)).suite.setup
            if not setup.failed or step.expected_setup_failure not in setup.message:
                print(
                    f"  FAIL step {index}: expected setup failure containing "
                    f"{step.expected_setup_failure!r}, got {setup.status}: {setup.message}"
                )
                ok = False
        if step.expected_errors:
            errors = _execution_errors(output)
            for expected_error in step.expected_errors:
                if not any(expected_error in message for message in errors):
                    print(f"  FAIL step {index}: no execution error contains {expected_error!r}")
                    ok = False
        if step.min_pabot_queues:
            queues = _pabot_queues(output)
            print(f"  tests ran in {len(queues)} pabot queue item(s): {sorted(queues)}")
            if len(queues) < step.min_pabot_queues:
                print(f"  FAIL step {index}: expected at least {step.min_pabot_queues} queue items")
                ok = False
        ok = ok and report.ok
    return ok


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--pabot", action="store_true", help="run the main suite with pabot --testlevelsplit")
    parser.add_argument("--processes", type=int, default=4, help="pabot processes (default 4)")
    parser.add_argument("--only", nargs="+", metavar="RUN", help="'main' and/or scenario names")
    parser.add_argument("--no-scenarios", action="store_true", help="skip the scenario runs")
    parser.add_argument("--outputdir", default=str(ATEST_DIR / "logs"), help="default: atest/logs")
    parser.add_argument("--list", action="store_true", help="list scenarios and exit")
    parser.add_argument("-v", "--verbose", action="store_true", help="show full robot console output")
    args = parser.parse_args()

    if args.list:
        for s in SCENARIOS:
            print(f"{s.name:<30} {s.doc}")
        return 0

    outroot = Path(args.outputdir).resolve()
    os.environ.setdefault("PYTHONIOENCODING", "utf-8")
    # pabot starts its workers via PATH; make sure they use the same environment as this runner
    os.environ["PATH"] = str(Path(sys.executable).parent) + os.pathsep + os.environ.get("PATH", "")

    selected = set(args.only or [])
    unknown = selected - {"main"} - {s.name for s in SCENARIOS}
    if unknown:
        parser.error(f"unknown run(s): {', '.join(sorted(unknown))}. See --list.")
    results: dict[str, str] = {}
    if not selected or "main" in selected:
        ok = run_main(args, outroot)
        results["main" + (" (pabot)" if args.pabot else "")] = "PASS" if ok else "FAIL"
    if not args.no_scenarios:
        for scenario in SCENARIOS:
            if selected and scenario.name not in selected:
                continue
            ok = run_scenario(scenario, args, outroot)
            if scenario.known_issue:
                status = "XPASS" if ok else "XFAIL"
                print(f"  {status} known issue: {scenario.known_issue}")
            else:
                status = "PASS" if ok else "FAIL"
            results[f"scenario {scenario.name}"] = status

    print("\n### summary")
    for name, status in results.items():
        print(f"  {status:<5}  {name}")
    if any(s == "XPASS" for s in results.values()):
        print("  XPASS: a known issue seems to be fixed, remove 'known_issue' from the scenario.")
    return 0 if results and all(s in ("PASS", "XFAIL", "XPASS") for s in results.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
