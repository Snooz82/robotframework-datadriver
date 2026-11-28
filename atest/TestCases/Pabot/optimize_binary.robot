*** Settings ***
Documentation       optimize_pabot=Binary: with pabot --testlevelsplit --pabotlib all 40 tests must be executed exactly once.
Metadata            Expected Test Count    40
Library             DataDriver    file=pabot_data.csv    encoding=utf_8    optimize_pabot=Binary

Test Template       Check Index


*** Test Cases ***
Template    0


*** Keywords ***
Check Index
    [Arguments]    ${index}
    Should Be Equal    ${TEST_NAME}    Pabot Test ${{'%02d' % int($index)}}
