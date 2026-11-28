*** Settings ***
Documentation       DataDriver.search is kept for custom readers that import it
...                 (DataDriver <= 1.11 shipped its own copy of Robot Framework's variable search).
...                 It is deprecated: new code should use robot.variables.search_variable.
Metadata            Expected Test Count    1
Library             search_module_usage.py


*** Test Cases ***
Old DataDriver.search API Still Works
    ${r}=    Old Search Api Results
    Should Be True    ${r}[deprecation_warning]
    @{scalar}=    Create List    ${True}    user    ${{['name']}}    \${user}
    Should Be Equal    ${{list($r['scalar'])}}    ${scalar}
    Should Be Equal    ${r}[list]    ${{(True, True, False)}}
    Should Be Equal    ${r}[list_item_is_list]    ${False}
    Should Be Equal    ${r}[dict]    ${{(True, False)}}
    Should Be Equal    ${r}[text]    ${{(False, False)}}
    @{part}=    Create List    a${SPACE}    \${x}    ${SPACE}b
    Should Be Equal    ${{list($r['parts'][0])}}    ${part}
    Should Be Equal    ${r}[iterator][0][1]    \${x}
    Should Be Equal    ${r}[iterator][1]    ${{(' b ', '@' + '{y}')}}
    Should Be Equal    ${r}[iterator_len_bool]    ${{(2, True, False)}}
    Should Be Equal    ${r}[str][0]    \${user}[name][first]
    Should Be Equal    ${r}[str][1]    <no match>
    Should Be Equal    ${r}[searcher]    \${x}
    Should Be Equal    ${r}[resolved_base]    user
