*** Settings ***
Documentation       Library option exclude=slow removes T2 and T4.
Metadata            Expected Test Count    5
Library             DataDriver    file=tag_filter.csv    encoding=utf_8    exclude=slow

Test Template       Check Name


*** Test Cases ***
Test ${name}    x


*** Keywords ***
Check Name
    [Arguments]    ${name}
    Should Be Equal    ${TEST_NAME}    ${name}
