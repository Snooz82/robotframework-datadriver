*** Settings ***
Documentation       first/dd.robot and second/dd.robot have the same suite and test names.
...                 Only 'Run 2' of first/dd.robot fails (unless ${FIXED} is True), so a re-run
...                 must not run 'Run 2' of second/dd.robot.
...                 https://github.com/Snooz82/robotframework-datadriver/pull/90
...                 Run by run_atest.py scenario rerunfailed_same_name.
Metadata            Expected Test Count    2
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
