*** Settings ***
Documentation       A data file with only a header row generates no test.
Metadata            Expected Test Count    0
Library             DataDriver    encoding=utf_8

Test Template       Should Not Run


*** Test Cases ***
Empty ${a}    x


*** Keywords ***
Should Not Run
    [Arguments]    ${a}
    Fail    No test should be generated from an empty data file.
