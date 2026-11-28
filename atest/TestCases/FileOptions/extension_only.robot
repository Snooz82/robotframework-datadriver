*** Settings ***
Documentation       file=.csv (only an extension) searches <suite name>.csv next to the suite.
Metadata            Expected Test Count    2
Library             DataDriver    file=.csv    encoding=utf_8

Test Template       Source Should Be


*** Test Cases ***
Template    template


*** Keywords ***
Source Should Be
    [Arguments]    ${source}
    Should Be Equal    ${source}    data file
