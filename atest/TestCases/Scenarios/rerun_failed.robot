*** Settings ***
Documentation       Tests 'Run 3', 'Run 6' and 'Run 9 | Pipe' fail unless ${FIXED} is True.
...                 https://github.com/Snooz82/robotframework-datadriver/issues/100
...                 https://github.com/Snooz82/robotframework-datadriver/issues/61 (with pabot)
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
    ${queue}=    Get Variable Value    ${PABOTQUEUEINDEX}    none
    Set Tags    pabot-queue:${queue}
    IF    ${fail} and not ${FIXED}    Fail    planned failure
