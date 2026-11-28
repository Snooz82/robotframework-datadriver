*** Settings ***
Documentation       dialect=excel-tab: tab separated file.
Metadata            Expected Test Count    3
Library             DataDriver    file=dialect_excel_tab.tsv    encoding=utf_8    dialect=excel-tab    reader_class=csv_reader

Test Template       Values Should Be


*** Test Cases ***
Dialect ${a}    x    x    x


*** Keywords ***
Values Should Be
    [Arguments]    ${a}    ${b}    ${expected}
    Should Be Equal    ${a}|${b}    ${expected}
