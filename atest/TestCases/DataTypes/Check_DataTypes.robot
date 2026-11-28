*** Settings ***
Metadata            Expected Test Count    7
Library             DataDriver    encoding=utf8

Test Template       Test


*** Test Cases ***
Template


*** Keywords ***
Test
    [Arguments]    ${scalar}    ${list}    ${list_eval}    ${dict}    ${dict_eval}    ${eval}    ${exp_eval}    ${user}
    Run Keyword    ${scalar}    ${eval}    ${exp_eval}
    FOR    ${item}    ${exp}    IN ZIP    ${list}    ${list_eval}
        Should Be Equal    ${item}    ${exp}
    END
    FOR    ${Key}    IN    @{dict_eval}
        Should Be Equal    ${dict.${Key}}    ${dict_eval}[${Key}]
    END
    Validate User    ${user}

Sum List
    [Arguments]    ${inputs}    ${expected}
    ${sum}=    Set Variable    ${0}
    FOR    ${item}    IN    @{inputs}
        ${sum}=    Evaluate    int($item) + int($sum)
    END
    Should Be Equal As Integers    ${sum}    ${expected}

Whos Your Daddy
    [Arguments]    ${input}    ${expected}
    Should Be Equal    ${input}[Daddy]    ${expected}

Validate User
    [Arguments]    ${user}
    Should Be Equal    ${user}[id]    ${user}[chk][id]
    Should Be Equal    ${user.name.first}    ${user}[chk][name][first]
    Should Be Equal    ${user}[name][last]    ${user}[chk][name][last]
