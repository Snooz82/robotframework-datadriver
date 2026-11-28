*** Settings ***
Documentation       The number of tests must match the rows pict generates (count_checker runs pict).
...                 PICT output differs between platforms (e.g. 280 vs 281 with /o:3).
Metadata            Expected Test Count    pict:defaults_pict.pict
Library             DataDriver    .pict

Suite Setup         Log To Console    Setup
Suite Teardown      Log To Console    Teardown
Test Template       Check Variables


*** Variables ***
${Default_Tags}=    []


*** Test Cases ***    ${var_1}    ${var_2}
default ${var_1} ${var_2}    a    a


*** Keywords ***
Check Variables
    [Arguments]    ${var_1}    ${var_2}
    Should Not Be Equal As Strings    ${var_1}    ${var_2}
