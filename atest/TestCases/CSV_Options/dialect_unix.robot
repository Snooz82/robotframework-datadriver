*** Settings ***
Documentation       dialect=unix: comma separated with \\n line terminator.
Metadata            Expected Test Count    3
Library             DataDriver    file=dialect_unix.csv    encoding=utf_8    dialect=unix

Test Template       Values Should Be


*** Test Cases ***
Dialect ${a}    x    x    x


*** Keywords ***
Values Should Be
    [Arguments]    ${a}    ${b}    ${expected}
    Should Be Equal    ${a}|${b}    ${expected}
