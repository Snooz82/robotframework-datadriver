*** Settings ***
Documentation       An include pattern that matches no data row generates no test.
Metadata            Expected Test Count    0
Library             DataDriver    file=tag_filter.csv    encoding=utf_8    include=doesnotexist

Test Template       Check Name


*** Test Cases ***
Test ${name}    x


*** Keywords ***
Check Name
    [Arguments]    ${name}
    Should Be Equal    ${TEST_NAME}    ${name}
