*** Settings ***
Documentation       Two pict readers that are created at the same time (same time.monotonic()
...                 value, like parallel pabot processes on Windows) must not share their
...                 generated file. Known issue #10 in atest/KNOWN_ISSUES.md.
Metadata            Expected Test Count    1
Library             pict_parallel.py


*** Test Cases ***
Parallel Pict Readers Get Their Own Data
    ${counts}=    Read Pict Twice With Same Timestamp    ${CURDIR}/defaults_pict.pict
    Should Be Equal    ${counts}[0]    ${counts}[1]
    Should Be True    ${counts}[0] > 0
