*** Settings ***
Documentation       A DataDriver start error must fail the suite setup, not run the placeholder.
...                 https://github.com/Snooz82/robotframework-datadriver/issues/109
Metadata            Expected Test Count    1
Library             DataDriver    file=missing.csv    config_keyword=${CONFIG}

Suite Setup         Log    Original setup
Test Tags           scenario
Test Template       Order Pizza


*** Variables ***
${CONFIG}           ${EMPTY}


*** Test Cases ***
Template    placeholder


*** Keywords ***
Order Pizza
    [Arguments]    ${topping}
    Log    ${topping}

Fail Config
    [Arguments]    ${config}
    Fail    Invalid value for \${topping}
