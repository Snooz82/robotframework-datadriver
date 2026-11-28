*** Settings ***
Documentation       Without encoding option the file is read as cp1252 (incl. € and „“ which are not in latin-1).
Metadata            Expected Test Count    3
Library             DataDriver    file=encoding_default_cp1252.csv

Test Template       Codepoints Should Be


*** Test Cases ***
Encoding ${text}    x    x


*** Keywords ***
Codepoints Should Be
    [Arguments]    ${text}    ${codepoints}
    ${actual}=    Evaluate    " ".join(str(ord(c)) for c in $text)
    Should Be Equal    ${actual}    ${codepoints}
