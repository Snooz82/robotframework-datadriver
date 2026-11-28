*** Settings ***
Documentation       optimize_pabot=Atomic: generated tests whose name ends with whitespace (or contains
...                 a pipe) are executed with pabot --testlevelsplit as well.
...                 Known issue #7 in atest/KNOWN_ISSUES.md.
Metadata            Expected Test Count    4
Library             DataDriver    file=pabot_whitespace.csv    encoding=utf_8    optimize_pabot=Atomic

Test Template       Name Should Be


*** Test Cases ***
Template    x


*** Keywords ***
Name Should Be
    [Arguments]    ${expected}
    Should Be Equal    ${TEST_NAME}    ${expected}
