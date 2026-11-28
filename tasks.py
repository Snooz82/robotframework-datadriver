"""Development tasks for robotframework-datadriver.

Install the dev requirements with ``pip install -e ".[xls,dev]"`` and run ``invoke --list``.
"""

from __future__ import annotations

import json
import os
import shutil
import sys
import tomllib
from inspect import getdoc
from pathlib import Path

from invoke import Context, task

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src" / "DataDriver"
ATEST = ROOT / "atest"
PYTHON = f'"{sys.executable}"'
COVERAGE_REPORT = ROOT / "coverage_report"


def _remove(path: Path) -> None:
    if path.is_dir():
        shutil.rmtree(path)
    elif path.exists():
        path.unlink()


@task(help={"fix": "apply fixes and formatting instead of only checking"})
def lint(c: Context, fix: bool = False) -> None:
    """Lint and check formatting with ruff."""
    with c.cd(ROOT):
        if fix:
            c.run(f"{PYTHON} -m ruff check --fix .")
            c.run(f"{PYTHON} -m ruff format .")
        else:
            c.run(f"{PYTHON} -m ruff check .")
            c.run(f"{PYTHON} -m ruff format --check .")


@task
def typecheck(c: Context) -> None:
    """Type check the package and its public API as used by others (atest/typing) with mypy."""
    with c.cd(ROOT):
        c.run(f"{PYTHON} -m mypy src/DataDriver")
    # checks against the *installed* DataDriver, like a user's project does (needs py.typed)
    with c.cd(ATEST / "typing"):
        c.run(f"{PYTHON} -m mypy --strict --no-incremental .")


@task
def format(c: Context) -> None:  # noqa: A001
    """Format the code and apply safe lint fixes (same as lint --fix)."""
    lint(c, fix=True)


@task
def readme(c: Context) -> None:
    """Generate Readme.rst from the DataDriver class docstring."""
    sys.path.insert(0, str(ROOT / "src"))
    from DataDriver import DataDriver

    doc_string = str(getdoc(DataDriver))
    text = doc_string.replace("\\", "\\\\").replace("\\\\*", "\\*")
    (ROOT / "Readme.rst").write_text(text, encoding="utf-8")
    print("Readme.rst written")


@task
def libdoc(c: Context) -> None:
    """Generate the keyword documentation (doc/DataDriver.html and docs/index.html)."""
    with c.cd(ROOT):
        for target in ("doc/DataDriver.html", "docs/index.html"):
            c.run(f"{PYTHON} -m robot.libdoc src/DataDriver {target}")


@task(pre=[readme, libdoc])
def docs(c: Context) -> None:
    """Generate Readme.rst and the libdoc html files."""


@task(
    help={
        "pabot": "run the main suites with pabot --testlevelsplit --pabotlib",
        "processes": "pabot processes (default 4)",
        "only": "run only these runs: 'main' and/or scenario names (repeatable)",
        "no-scenarios": "skip the scenario runs",
        "outputdir": "output directory (default atest/logs)",
        "verbose": "show the full robot console output",
        "list": "list the scenarios and exit",
        "coverage": "measure coverage of DataDriver (data in <outputdir>/coverage-robot|pabot)",
    },
    iterable=["only"],
)
def atest(
    c: Context,
    pabot: bool = False,
    processes: int = 4,
    only: list[str] | None = None,
    no_scenarios: bool = False,
    outputdir: str = "",
    verbose: bool = False,
    list: bool = False,  # noqa: A002
    coverage: bool = False,
) -> None:
    """Run the acceptance tests and verify the number of generated tests."""
    args = []
    if list:
        args.append("--list")
    if pabot:
        args += ["--pabot", "--processes", str(processes)]
    if only:
        args += ["--only", *only]
    if no_scenarios:
        args.append("--no-scenarios")
    if outputdir:
        args += ["--outputdir", f'"{Path(outputdir).resolve()}"']
    if verbose:
        args.append("--verbose")
    env = {}
    if coverage:
        output = Path(outputdir).resolve() if outputdir else ATEST / "logs"
        coverage_dir = output / f"coverage-{'pabot' if pabot else 'robot'}"
        _remove(coverage_dir)
        coverage_dir.mkdir(parents=True)
        # coverage.py starts in every (sub)process that sees COVERAGE_PROCESS_START
        env = {
            "COVERAGE_PROCESS_START": str(ROOT / "pyproject.toml"),
            "DATADRIVER_COVERAGE_DIR": str(coverage_dir),
        }
    with c.cd(ATEST):
        result = c.run(f"{PYTHON} run_atest.py {' '.join(args)}", env=env, warn=coverage)
    if coverage:
        with c.cd(ROOT):
            c.run(f"{PYTHON} -m coverage combine --quiet", env=env)
        print(f"coverage data: {coverage_dir / 'cov'}")
        if result.failed:
            sys.exit(result.exited)


def _coverage_files(data_dirs: list[str]) -> list[Path]:
    files = []
    for data_dir in data_dirs:
        for path in Path(data_dir).resolve().rglob("cov*"):
            if path.is_file() and (path.name == "cov" or path.name.startswith("cov.")):
                files.append(path)
    return files


@task(
    help={
        "data-dir": (
            "directory with coverage data files, searched recursively"
            " (repeatable, default atest/logs)"
        ),
    },
    iterable=["data_dir"],
)
def coverage_report(c: Context, data_dir: list[str] | None = None) -> None:
    """Combine coverage data, write reports to coverage_report/ and check fail_under."""
    files = _coverage_files(data_dir or [str(ATEST / "logs")])
    if not files:
        sys.exit("No coverage data found. Run 'invoke atest --coverage' first.")
    _remove(COVERAGE_REPORT)
    collect = COVERAGE_REPORT / "data"
    collect.mkdir(parents=True)
    for index, file in enumerate(files):
        shutil.copy(file, collect / f"cov.{index}")
    env = {"DATADRIVER_COVERAGE_DIR": str(collect)}
    with c.cd(ROOT):
        c.run(f"{PYTHON} -m coverage combine --quiet", env=env)
        c.run(f"{PYTHON} -m coverage html --quiet --fail-under=0", env=env)
        c.run(
            f'{PYTHON} -m coverage json --quiet --fail-under=0 -o "{COVERAGE_REPORT / "coverage.json"}"',
            env=env,
        )
        report = c.run(f"{PYTHON} -m coverage report", env=env, warn=True)
    totals = json.loads((COVERAGE_REPORT / "coverage.json").read_text(encoding="utf-8"))["totals"]
    branches = totals["covered_branches"] / max(totals["num_branches"], 1) * 100
    statements = totals["covered_lines"] / max(totals["num_statements"], 1) * 100
    total = totals["percent_covered"]
    threshold = _fail_under()
    lines = [
        "| coverage | value |\n|---|---|\n",
        f"| combined (statements + branches) | **{total:.1f} %** |\n",
        f"| branches | {totals['covered_branches']}/{totals['num_branches']} = {branches:.1f} % |\n",
        f"| statements | {totals['covered_lines']}/{totals['num_statements']} = {statements:.1f} % |\n",
        f"| fail_under | {threshold:.1f} % |\n",
    ]
    if total >= threshold + 0.5:
        lines.append(
            f"\nCoverage is {total - threshold:.1f} points above fail_under: raise"
            f" `fail_under` in pyproject.toml to {int(total * 10) / 10:.1f}.\n"
        )
    summary = "".join(lines)
    print(summary)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with Path(os.environ["GITHUB_STEP_SUMMARY"]).open("a", encoding="utf-8") as out:
            out.write("## DataDriver coverage\n\n" + summary)
    print(f"html report: {COVERAGE_REPORT / 'html' / 'index.html'}")
    if report.failed:
        sys.exit(f"Coverage {total:.1f} % is below fail_under {threshold:.1f} %.")


def _fail_under() -> float:
    config = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    return float(config["tool"]["coverage"]["report"].get("fail_under", 0))


@task
def clean(c: Context) -> None:
    """Remove build output, test logs and files generated by the acceptance tests."""
    for path in [ROOT / "dist", ROOT / "build", ATEST / "logs", COVERAGE_REPORT]:
        _remove(path)
    for pattern in ["TestCases/**/*.pictout"]:
        for path in ATEST.glob(pattern):
            _remove(path)
    for path in ROOT.glob("src/**/__pycache__"):
        _remove(path)


def _version() -> str:
    """``__version__`` of the package (flit reads the version from the same place)."""
    for line in (ROOT / "src" / "DataDriver" / "__init__.py").read_text().splitlines():
        if line.startswith("__version__"):
            return line.split("=", 1)[1].strip().strip("\"'")
    raise RuntimeError("__version__ not found in src/DataDriver/__init__.py")


@task
def build(c: Context) -> None:
    """Build sdist and wheel with flit."""
    _remove(ROOT / "dist")
    with c.cd(ROOT):
        c.run(f"{PYTHON} -m flit build")


@task(help={"repository": "repository name from ~/.pypirc, e.g. testpypi (default: PyPI)"})
def publish(c: Context, repository: str | None = None) -> None:
    """Build and upload the package with flit publish.

    Credentials: ~/.pypirc, the keyring, the environment variables FLIT_USERNAME and
    FLIT_PASSWORD (API token: username __token__), or flit asks for them.
    """
    version = _version()
    answer = input(f"Build and upload version {version} to {repository or 'PyPI'}? [y/N] ")
    if answer.strip().lower() != "y":
        print("Aborted.")
        return
    _remove(ROOT / "dist")
    with c.cd(ROOT):
        # without --repository flit uses PyPI ('pypi' would have to be in ~/.pypirc)
        option = f" --repository {repository}" if repository else ""
        c.run(f"{PYTHON} -m flit publish{option}")
