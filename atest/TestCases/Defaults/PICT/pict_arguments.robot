*** Settings ***
Documentation       The number of tests must match the rows pict generates (count_checker runs pict).
...                 PICT output differs between platforms (e.g. 280 vs 281 with /o:3).
Metadata            Expected Test Count    pict:pict_arg.pict /o:3
Library             DataDriver    pict_arg.pict    pict_options=/o:3
Library             Collections

Test Template       Check Variables


*** Variables ***
@{COMBO}=       @{EMPTY}


*** Test Cases ***    ${var_1}    ${var_2}
${Type}_${Size}_${Format method}_${File system}_${Cluster size}_${Compression}


*** Keywords ***
Check Variables
    [Arguments]    ${Type}    ${Size}    ${Format method}    ${File system}    ${Cluster size}    ${Compression}
    ${comb}=    Set Variable    ${Type} ${Size} ${Format method} ${File system} ${Cluster size} ${Compression}
    IF    $comb in $COMBO    Fail    "${comb}" is doubled...
    Append To List    ${COMBO}    ${comb}
