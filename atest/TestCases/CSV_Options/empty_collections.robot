*** Settings ***
Documentation       Empty cells of @{list} and &{dict} columns result in an empty list and an empty dict.
Metadata            Expected Test Count    1
Library             DataDriver    encoding=utf_8

Test Template       Should Be Empty Collections


*** Test Cases ***
Template    x    x


*** Keywords ***
Should Be Empty Collections
    [Arguments]    ${list}    ${dict}
    Should Be Equal    ${list}    ${{[]}}
    Should Be Equal    ${{dict($dict)}}    ${{{}}}
