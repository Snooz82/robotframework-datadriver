*** Settings ***
Documentation       The order of the argument columns does not matter.
Metadata            Expected Test Count    1
Library             DataDriver    encoding=utf_8

Test Template       Ordered


*** Test Cases ***
Template    x    x    x


*** Keywords ***
Ordered
    [Arguments]    ${first}    ${second}    ${third}
    Should Be Equal    ${first}${second}${third}    123
