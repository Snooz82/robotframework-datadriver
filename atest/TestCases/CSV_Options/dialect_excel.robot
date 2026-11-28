*** Settings ***
Documentation       dialect=excel: comma separated, quoted values may contain the separator.
Metadata            Expected Test Count    3
Library             DataDriver    file=dialect_excel.csv    encoding=utf_8    dialect=excel

Test Template       Values Should Be


*** Test Cases ***
Dialect ${a}    x    x    x


*** Keywords ***
Values Should Be
    [Arguments]    ${a}    ${b}    ${expected}
    Should Be Equal    ${a}|${b}    ${expected}
