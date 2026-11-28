*** Settings ***
Documentation       encoding=utf_8_sig reads UTF-8 files with BOM, as written by MS Excel 'CSV UTF-8'.
Metadata            Expected Test Count    5
Library             DataDriver    file=encoding_utf_8_sig.csv    encoding=utf_8_sig

Test Template       Codepoints Should Be


*** Test Cases ***
Encoding ${text}    x    x


*** Keywords ***
Codepoints Should Be
    [Arguments]    ${text}    ${codepoints}
    ${actual}=    Evaluate    " ".join(str(ord(c)) for c in $text)
    Should Be Equal    ${actual}    ${codepoints}
