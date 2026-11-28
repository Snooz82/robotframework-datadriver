*** Settings ***
Documentation       Empty cells of @{list} and &{dict} columns result in an empty list and an empty dict.
...
...                 KNOWN ISSUE: an empty &{dict} cell fails with
...                 "Expected even number of keys and values, got 1."
Metadata            Expected Test Count    1
Library             DataDriver    encoding=utf_8

Test Tags           failing
Test Template       Should Be Empty Collections


*** Test Cases ***
Template    x    x


*** Keywords ***
Should Be Empty Collections
    [Arguments]    ${list}    ${dict}
    Should Be Equal    ${list}    ${{[]}}
    Should Be Equal    ${{dict($dict)}}    ${{{}}}
