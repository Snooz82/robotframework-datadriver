*** Settings ***
Documentation       The config keyword generates the data file and hands it over as file=.
...                 The file is written to the output directory: with pabot the config keyword
...                 also runs in the dispatching process, which has no suite teardown.
Metadata            Expected Test Count    2
Library             OperatingSystem
Library             DataDriver    dialect=excel    encoding=utf_8    config_keyword=Config

Suite Setup         Suite Setup Keyword
Suite Teardown      Remove File    ${OUTPUT DIR}/test321.csv
Test Template       The Test Keyword


*** Test Cases ***
Test    aaa


*** Keywords ***
Suite Setup Keyword
    Log    This is the single Suite Setup

The Test Keyword
    [Arguments]    ${var}
    Log To Console    ${var}

Config
    [Arguments]    ${original_config}
    Log To Console    ${original_config.dialect}
    Create File    ${OUTPUT DIR}/test321.csv
    ...    *** Test Cases ***,\${var},\nTestCase1,111,\nTestCase2,222,
    ${new_config}=    Create Dictionary    file=${OUTPUT DIR}/test321.csv
    RETURN    ${new_config}
