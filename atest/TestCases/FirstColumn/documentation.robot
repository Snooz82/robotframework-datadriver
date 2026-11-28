*** Settings ***
Documentation       The [Documentation] column is the first column of the data file.
...                 https://github.com/Snooz82/robotframework-datadriver/pull/63
Metadata            Expected Test Count    2
Library             DataDriver    encoding=utf_8

Test Template       Check


*** Test Cases ***
Documentation should be ${expected}


*** Keywords ***
Check
    [Arguments]    ${expected}
    Should Be Equal    ${TEST DOCUMENTATION}    ${expected}
