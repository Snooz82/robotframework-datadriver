*** Settings ***
Documentation       encoding=utf_16 (with BOM).
Metadata            Expected Test Count    5
Library             DataDriver    file=encoding_utf_16.csv    encoding=utf_16

Test Template       Codepoints Should Be


*** Test Cases ***
Encoding ${text}    x    x


*** Keywords ***
Codepoints Should Be
    [Arguments]    ${text}    ${codepoints}
    ${actual}=    Evaluate    " ".join(str(ord(c)) for c in $text)
    Should Be Equal    ${actual}    ${codepoints}
