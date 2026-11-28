*** Settings ***
Metadata            Expected Test Count    93
Library             DataDriver    reader_class=TestCases/custom_reader/custom_reader.py    optimize_pabot=equal
...                     min=0    max=93

Test Template       check vars


*** Test Cases ***
test default    1    2


*** Keywords ***
check vars
    [Arguments]    ${var_1}    ${var_2}
    Should Be Equal As Integers    ${var_1}    ${var_2}
    Should Be True    ${{isinstance($var1, int)}}
    Should Be True    ${{isinstance($var2, str)}}
