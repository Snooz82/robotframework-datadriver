*** Settings ***
Documentation       file_search_strategy=REGEX takes the first file in the folder given by file= that matches file_regex.
...
...                 KNOWN ISSUE: the regex search iterates the current working dir instead of file=.
Metadata            Expected Test Count    2
Library             DataDriver    file=${CURDIR}/regex_data    file_search_strategy=REGEX    file_regex=(?i)(.*?)(\\.csv)    encoding=utf_8

Test Tags           failing

Test Template       Source Should Be


*** Test Cases ***
Template    template


*** Keywords ***
Source Should Be
    [Arguments]    ${source}
    Should Be Equal    ${source}    data file
