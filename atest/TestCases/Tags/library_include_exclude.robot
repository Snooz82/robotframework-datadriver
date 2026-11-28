*** Settings ***
Documentation       include=smokeORregression and exclude=slow selects T1, T3, T5.
Metadata            Expected Test Count    3
Library             DataDriver    file=tag_filter.csv    encoding=utf_8    include=smokeORregression    exclude=slow

Test Template       Check Name


*** Test Cases ***
Test ${name}    x


*** Keywords ***
Check Name
    [Arguments]    ${name}
    Should Be Equal    ${TEST_NAME}    ${name}
