*** Settings ***
Documentation       A .tsv file without reader_class is read by the csv reader.
...
...                 KNOWN ISSUE: the reader is selected by file extension and there is no
...                 tsv_reader, so .tsv files need reader_class=csv_reader.
Metadata            Expected Test Count    3
Library             DataDriver    file=dialect_excel_tab.tsv    encoding=utf_8    dialect=excel-tab
Test Tags           failing

Test Template       Values Should Be


*** Test Cases ***
Dialect ${a}    x    x    x


*** Keywords ***
Values Should Be
    [Arguments]    ${a}    ${b}    ${expected}
    Should Be Equal    ${a}|${b}    ${expected}
