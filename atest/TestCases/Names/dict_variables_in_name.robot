*** Settings ***
Documentation       Variables in the template test name are replaced with the values of the row,
...                 including dictionary item access, extended (dot) syntax and nested items.
...                 https://github.com/Snooz82/robotframework-datadriver/issues/84
Metadata            Expected Test Count    2
Library             DataDriver    encoding=utf_8

Test Template       Name Should Be


*** Test Cases ***
${ARGS}[CATEGORY] - ${ARGS.SYSTEM_ID} - ${user.name.first} - ${plain}    x    x    x    x


*** Keywords ***
Name Should Be
    [Arguments]    ${ARGS}    ${user}    ${plain}    ${expected_name}
    Should Be Equal    ${TEST_NAME}    ${expected_name}
