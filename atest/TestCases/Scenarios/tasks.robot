*** Settings ***
Documentation       DataDriver works with *** Tasks *** (RPA mode) and a data file with a *** Tasks *** header.
...                 Run by run_atest.py scenario tasks (robot --rpa).
Metadata            Expected Test Count    3
Library             DataDriver    encoding=utf_8

Test Tags           scenario
Task Template       Do Task


*** Tasks ***
Template    x


*** Keywords ***
Do Task
    [Arguments]    ${item}
    Should Be True    ${item} > 0
