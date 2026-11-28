*** Settings ***
Documentation       The Library import says Equal. The variable ${DATADRIVER_OPTIMIZE_PABOT}
...                 overrides it for the whole run: with Atomic every test is an own pabot queue item.
...                 An invalid value fails the suite.
...                 https://github.com/Snooz82/robotframework-datadriver/issues/118
...                 Run by run_atest.py scenario optimize_pabot_override.
Metadata            Expected Test Count    6
Library             DataDriver    encoding=utf_8    optimize_pabot=Equal

Test Tags           scenario
Test Template       Check Index


*** Test Cases ***
Template    0


*** Keywords ***
Check Index
    [Arguments]    ${index}
    ${queue}=    Get Variable Value    ${PABOTQUEUEINDEX}    none
    Set Tags    pabot-queue:${queue}
    Should Be Equal    ${TEST_NAME}    Override Test ${index}
