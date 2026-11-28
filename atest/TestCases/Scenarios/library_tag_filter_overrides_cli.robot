*** Settings ***
Documentation       include= of the library import is used instead of robot --include.
...                 Run by run_atest.py scenario library_filter_overrides_cli with --include smoke.
Metadata            Expected Test Count    3
Library             DataDriver    file=../Tags/tag_filter.csv    encoding=utf_8    include=regression

Test Tags           scenario    smoke
Test Template       Check Name


*** Test Cases ***
Template    x


*** Keywords ***
Check Name
    [Arguments]    ${name}
    Should Be Equal    ${TEST_NAME}    ${name}
