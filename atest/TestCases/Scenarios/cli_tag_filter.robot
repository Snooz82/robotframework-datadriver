*** Settings ***
Documentation       robot --include / --exclude filter the generated tests by the tags of the data file.
...                 The template test needs the tag smoke, otherwise robot --include smoke would remove
...                 the whole suite before DataDriver is called. Run by run_atest.py scenarios cli_*.
Metadata            Expected Test Count    7
Library             DataDriver    file=../Tags/tag_filter.csv    encoding=utf_8

Test Tags           scenario    smoke
Test Template       Check Name


*** Test Cases ***
Template    x


*** Keywords ***
Check Name
    [Arguments]    ${name}
    Should Be Equal    ${TEST_NAME}    ${name}
