### Environment

To test DataDriver i would strongly recomment to create virtual environment.

Steps:
- First fork DataDriver
- Clone the fork to you disk
- in your terminal execute `python -m venv .venv` in the main folder of robotframework-datadriver
- activate that virtual environment (unix: `source .venv/bin/activate`)
- install DataDriver editable from source together with all dev requirements `pip install -e ".[xls,dev]"`
- all development actions are [invoke](https://www.pyinvoke.org/) tasks, see `invoke --list`:
  - `invoke lint` (ruff check + format check), `invoke format` (apply ruff fixes and formatting)
  - `invoke typecheck` (mypy on the package and on `atest/typing` against the installed package)
  - `invoke readme`, `invoke libdoc`, `invoke docs` (both)
  - `invoke atest`, `invoke atest --pabot`
  - `invoke build`, `invoke publish`, `invoke clean`

### ATests

Run the acceptance tests with `invoke atest`.
The data-driven PICT tests need the [pict](https://github.com/microsoft/pict) binary on `PATH`.

The runner executes:

- **main**: all suites in `atest/TestCases`, except the tags `performance`, `failing`, `filtered` and `scenario`.
- **scenarios**: suites tagged `scenario` that need special command line options
  (`DYNAMICTEST(S)`, `--include`/`--exclude`, `--rpa`, the `rerunfailed` prerunmodifier, `DATADRIVER_OPTIMIZE_PABOT`).
  See `invoke atest --list`.

After every run, `atest/count_checker.py` checks that each data-driven suite generated exactly the
expected number of tests. Each suite declares that number in its settings:

```robotframework
*** Settings ***
Metadata            Expected Test Count    12
```

A new suite without this metadata fails the check. Scenarios define their own expected counts in `run_atest.py`.

Useful options: `--only main --only dynamictests`, `--no-scenarios`, `--verbose` (full robot output), `--outputdir`.

A test for a known, not yet fixed bug is excluded from CI by the `failing` tag on the suite,
`known_issue=` on a scenario in `run_atest.py` or an entry in `PABOT_KNOWN_ISSUES` in `run_atest.py`
(the last two report XFAIL, and XPASS once the bug is fixed). Remove the marker with the fix.
`Some_Fail/2_of_10_fail.robot` and `Timeouts/timeout.robot` fail on purpose and are tagged `failing`.

#### Pabot tests

`invoke atest --pabot` runs the main suites with
`pabot --testlevelsplit --pabotlib --processes 4` and checks the counts on the merged output.
Suites tagged `nopabot` are excluded.

### Coverage

`invoke atest --coverage` (also with `--pabot`) measures statement and branch coverage of DataDriver in
all robot/pabot processes. `invoke coverage-report` combines the data, writes `coverage_report/html` and
fails if the combined coverage is below `fail_under` in `pyproject.toml`.
When coverage improves, raise `fail_under`; the report prints a hint.

### CI

`.github/workflows/tests.yml` runs the same invoke tasks: `lint`, `build`, `docs` and `atest` on
Ubuntu and Windows for all supported Python versions and Robot Framework minor versions
(not every combination), plus pabot runs. A final job combines the coverage of all jobs and fails below
`fail_under`.

### Release

1. Set `__version__` in `src/DataDriver/__init__.py` (flit reads the version from there) and run
   `invoke docs`, so Readme and libdoc show the new version. Commit and merge to `main`.
2. `invoke publish` builds sdist and wheel with flit and uploads them to PyPI after a confirmation
   (`invoke publish --repository testpypi` for a test upload, the repository must be in `~/.pypirc`).
   Credentials come from `~/.pypirc`, the keyring or `FLIT_USERNAME`/`FLIT_PASSWORD`
   (for an API token the username is `__token__`); otherwise flit asks for them.
3. Tag the release commit with the version (e.g. `1.12.0`) and create the GitHub release.
