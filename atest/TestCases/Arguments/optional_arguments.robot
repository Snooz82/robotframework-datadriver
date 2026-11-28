*** Settings ***
Documentation       Arguments of the template keyword that have a default value do not need a column.
...                 Columns that are not an argument of the template keyword are ignored.
Metadata            Expected Test Count    2
Library             DataDriver    encoding=utf_8

Test Tags           rf7only
Test Template       Keyword With Defaults


*** Test Cases ***
Template    x    x


*** Keywords ***
Keyword With Defaults
    [Arguments]    ${a}    ${b}=default b    ${c}=default c
    Should Be Equal    ${b}    default b
    IF    $a == 'x'
        Should Be Equal    ${c}    set
    ELSE
        Should Be Equal    ${c}    ${EMPTY}
    END
