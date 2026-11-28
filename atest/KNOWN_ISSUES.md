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
| 3 | An empty `&{dict}` cell fails with "Expected even number of keys and values, got 1." (an empty `@{list}` cell works). | `TestCases/CSV_Options/empty_collections.robot` | `failing` |
| 4 | `sheet_name=1` looks for a sheet *named* `"1"`: the argument is typed `str \| int`, so Robot Framework passes the string. | `TestCases/Defaults/XLS/defaults_xlsx_sheet_index.robot` | `failing` |
| 5 | `file_search_strategy=REGEX` iterates the current working directory (`Path().iterdir()`) instead of the folder given in `file=`. | `TestCases/FileOptions/file_search_strategy_regex.robot` | `failing` |
| 6 | `DataDriver.rerunfailed` sets `${DYNAMICTESTS}` as a scalar variable with several values. RF 6.1 and 7.x join them with spaces into one string, so no generated test matches and nothing is re-run. | scenario `rerunfailed` | `known_issue=` |
| 7 | `pabot --testlevelsplit` loses generated tests whose names end with whitespace: the name does not survive the `DYNAMICTESTS` round trip. | 6 suites, see `PABOT_KNOWN_ISSUES` | `PABOT_KNOWN_ISSUES` |
| 8 | With pabot, the config keyword runs in the dispatching process, but DataDriver removes that process's suite teardown, so files the keyword creates are never deleted (`ConfigKeyword/*test321.csv`). | `TestCases/ConfigKeyword/config_keyword_generate_file.robot` | gitignored |
| 9 | RF < 7.3: DataDriver creates `Importer("DataReader")` without a logger. Importing a reader by path whose module name is already loaded from another path (e.g. `csv_reader` from site-packages, then `../src/DataDriver/csv_reader.py`) fails with `'NoneType' object has no attribute 'info'`. Only visible with a regular (non-editable) install. | `TestCases/csv_reader_config/reader_by_path.robot` (after `reader_by_filename.robot`) | `main_known_issues()` for RF < 7.3 |
| 10 | Windows + pabot: `pict_reader` names its temporary file `<model><time.monotonic()>.pictout` in the working directory. On Windows `time.monotonic()` has ~15 ms resolution, so parallel processes use the same file and fail with `PermissionError: [WinError 32]`; the affected processes fall back to the template test. Depends on timing. | `TestCases/Defaults/PICT/*.robot` with pabot on Windows | `main_known_issues()` for pabot on Windows |

Other findings, not covered by a test yet:

- `search.py` `VariableMatch.__str__` uses `self.item` instead of `self.items`, so it raises `AttributeError`.
- `DataDriver.py` contains an invalid escape sequence `'\*'` in a non-raw docstring, which raises `SyntaxWarning` on Python 3.12+.
- Pre-existing `failing` suites: `Some_Fail/2_of_10_fail.robot` (fails on purpose) and `Timeouts/timeout.robot`.
