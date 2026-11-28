*** Settings ***
Documentation       Template test names: item and extended (dot) access to arguments are resolved
...                 (https://github.com/Snooz82/robotframework-datadriver/issues/84), everything
...                 else behaves like in DataDriver 1.11.2 (plain text replacement of the argument
...                 names, case sensitive).
Metadata            Expected Test Count    6
Library             name_resolution.py

Test Template       Name Should Resolve To


*** Test Cases ***    NAME    EXPECTED
Plain Argument    a \${plain} b    a p1 b
Item And Extended Access    \${ARGS}[CATEGORY] - \${ARGS.SYSTEM_ID}    catA - id1
Other Case Is No Argument    \${Plain}    \${Plain}
Inline Python Gets Text Replacement    \${{'\${plain}'.upper()}}    \${{'p1'.upper()}}
Nested Variable Gets Text Replacement    \${x_\${plain}}    \${x_p1}
Custom Reader Keys Without Variable Syntax
    [Template]    Custom Reader Name Should Resolve To
    Test fooarg    Test 1


*** Keywords ***
Name Should Resolve To
    [Arguments]    ${name}    ${expected}
    ${resolved}=    Resolve Template Name    ${name}
    Should Be Equal    ${resolved}    ${expected}

Custom Reader Name Should Resolve To
    [Arguments]    ${name}    ${expected}
    ${resolved}=    Resolve Custom Reader Name    ${name}
    Should Be Equal    ${resolved}    ${expected}
