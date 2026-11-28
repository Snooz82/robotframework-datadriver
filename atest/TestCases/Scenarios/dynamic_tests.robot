*** Settings ***
Documentation       Selection of generated tests with ${DYNAMICTEST} and ${DYNAMICTESTS}.
...                 Run by run_atest.py scenarios dynamictest*.
Metadata            Expected Test Count    6
Library             DataDriver    encoding=utf_8

Test Tags           scenario
Test Template       Selected


*** Test Cases ***
Template    x


*** Keywords ***
Selected
    [Arguments]    ${index}
    Log    ${index}
