*** Settings ***
Documentation       file= relative to the suite folder using ../
Metadata            Expected Test Count    2
Library             DataDriver    file=../FileOptions/data/relative.csv    encoding=utf_8

Test Template       Source Should Be


*** Test Cases ***
Template    template


*** Keywords ***
Source Should Be
    [Arguments]    ${source}
    Should Be Equal    ${source}    data file
