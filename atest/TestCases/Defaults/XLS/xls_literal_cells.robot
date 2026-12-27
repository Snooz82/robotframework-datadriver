*** Settings ***
Metadata            Expected Test Count    2
Library             literal_cells.py

Test Template       Check Literal Cells


*** Test Cases ***    PRESERVE TYPES    QUANTITY
As Strings            ${False}          0
With Native Types     ${True}           ${0}


*** Keywords ***
Check Literal Cells
    [Arguments]    ${preserve_types}    ${quantity}
    ${row}=    Read Literal Cells    ${preserve_types}
    Should Be Equal    ${row.test_case_name}    NA
    Should Be Equal    ${row.arguments}[\${code}]    null
    Should Be Equal    ${row.arguments}[\${blank}]    ${EMPTY}
    Should Be Equal    ${row.arguments}[\${quantity}]    ${quantity}
