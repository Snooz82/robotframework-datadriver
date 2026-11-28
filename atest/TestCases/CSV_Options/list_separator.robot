*** Settings ***
Documentation       listseperator=| changes the separator of @{list} and &{dict} cells.
Metadata            Expected Test Count    2
Library             DataDriver    file=list_separator.csv    encoding=utf_8    listseperator=|

Test Template       Collections Should Be


*** Test Cases ***
List Separator    x    x    x    x


*** Keywords ***
Collections Should Be
    [Arguments]    ${list}    ${dict}    ${expected_list}    ${expected_dict}
    Should Be Equal    ${list}    ${{${expected_list}}}
    Should Be Equal    ${{dict($dict)}}    ${{${expected_dict}}}
