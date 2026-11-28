*** Settings ***
Metadata            Expected Test Count    2
Library             OperatingSystem
Library             DataDriver    dialect=excel    encoding=utf_8    config_keyword=Config

Suite Setup         Suite Setup Keyword
Suite Teardown      Remove File    ${CURDIR}/${random}test321.csv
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
    Set Global Variable    ${random}    ${{random.randint(0,1000)}}
    Create File    ${CURDIR}/${random}test321.csv
    ...    *** Test Cases ***,\${var},\nTestCase1,111,\nTestCase2,222,
    ${new_config}=    Create Dictionary    file=${random}test321.csv
    RETURN    ${new_config}
