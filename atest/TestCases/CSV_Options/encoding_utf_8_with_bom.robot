*** Settings ***
Documentation       encoding=utf_8 with a file that starts with a BOM. The BOM must not break the header detection.
Metadata            Expected Test Count    5
Library             DataDriver    file=encoding_utf_8_sig.csv    encoding=utf_8

Test Template       Codepoints Should Be


*** Test Cases ***
Encoding ${text}    x    x


*** Keywords ***
Codepoints Should Be
    [Arguments]    ${text}    ${codepoints}
    ${actual}=    Evaluate    " ".join(str(ord(c)) for c in $text)
    Should Be Equal    ${actual}    ${codepoints}
