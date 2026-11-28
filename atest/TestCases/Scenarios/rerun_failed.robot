*** Settings ***
Documentation       Tests 'Run 3', 'Run 6' and 'Run 9' fail unless ${FIXED} is True.
...                 Run by run_atest.py scenario rerunfailed.
Metadata            Expected Test Count    10
Library             DataDriver    encoding=utf_8

Test Tags           scenario
Test Template       Maybe Fail


*** Variables ***
${FIXED}            False


*** Test Cases ***
Template    False


*** Keywords ***
Maybe Fail
    [Arguments]    ${fail}
    IF    ${fail} and not ${FIXED}    Fail    planned failure
