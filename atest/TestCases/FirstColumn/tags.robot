*** Settings ***
Documentation       The [Tags] column is the first column of the data file.
...                 https://github.com/Snooz82/robotframework-datadriver/pull/63
Metadata            Expected Test Count    3
Library             Collections
Library             DataDriver    encoding=utf_8

Test Template       Check


*** Test Cases ***
Tags should contain ${expected}


*** Keywords ***
Check
    [Arguments]    ${expected}
    ${expected}=    Evaluate    [t for t in $expected.split(",") if t]
    Lists Should Be Equal    ${TEST TAGS}    ${expected}    ignore_order=True
