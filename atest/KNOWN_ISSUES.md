# Known issues found by the acceptance tests

Each issue below has an acceptance test that describes the expected behaviour. Until the
issue is fixed, that test is excluded from CI by one of these markers:

- the `failing` tag on the suite (the main run excludes it)
- `known_issue=` on a scenario in `run_atest.py` (the run reports XFAIL)
- an entry in `PABOT_KNOWN_ISSUES` in `run_atest.py` (the run reports XFAIL)

When you fix an issue, remove its marker. A known issue that starts passing is reported as XPASS.

| # | Issue | Test | Marker |
|---|-------|------|--------|

Other findings, not covered by a test yet:

- Pre-existing `failing` suites: `Some_Fail/2_of_10_fail.robot` (fails on purpose) and `Timeouts/timeout.robot`.
