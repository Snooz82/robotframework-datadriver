# Known issues found by the acceptance tests

Each issue below has an acceptance test that describes the expected behaviour. Until the
issue is fixed, that test is excluded from CI by one of these markers:

- the `failing` tag on the suite (the main run excludes it)
- `known_issue=` on a scenario in `run_atest.py` (the run reports XFAIL)
- an entry in `PABOT_KNOWN_ISSUES` in `run_atest.py` (the run reports XFAIL)

When you fix an issue, remove its marker. A known issue that starts passing is reported as XPASS.

| # | Issue | Test | Marker |
|---|-------|------|--------|
| 1 | `handle_template_tags=DefaultTags`: an empty `[Tags]` cell is read as `['']`, so it counts as "tags are set" and the template tags are not added. | `TestCases/Tags/handle_template_tags_default.robot` | `failing` |
| 2 | `.tsv` files are not read without `reader_class=csv_reader`: the reader is chosen by file extension and there is no `tsv_reader`. The docs say "CSV / TSV". | `TestCases/CSV_Options/tsv_without_reader_class.robot` | `failing` |
| 7 | `pabot --testlevelsplit` loses generated tests whose names end with whitespace: the name does not survive the `DYNAMICTESTS` round trip. | 6 suites, see `PABOT_KNOWN_ISSUES` | `PABOT_KNOWN_ISSUES` |
| 8 | With pabot, the config keyword runs in the dispatching process, but DataDriver removes that process's suite teardown, so files the keyword creates are never deleted (`ConfigKeyword/*test321.csv`). | `TestCases/ConfigKeyword/config_keyword_generate_file.robot` | gitignored |
| 10 | Windows + pabot: `pict_reader` names its temporary file `<model><time.monotonic()>.pictout` in the working directory. On Windows `time.monotonic()` has ~15 ms resolution, so parallel processes use the same file and fail with `PermissionError: [WinError 32]`; the affected processes fall back to the template test. Depends on timing. | `TestCases/Defaults/PICT/*.robot` with pabot on Windows | `main_known_issues()` for pabot on Windows |

Other findings, not covered by a test yet:

- Pre-existing `failing` suites: `Some_Fail/2_of_10_fail.robot` (fails on purpose) and `Timeouts/timeout.robot`.
