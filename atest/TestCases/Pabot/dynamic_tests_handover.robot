*** Settings ***
Documentation       The names of the tests DataDriver hands over to a pabot worker must arrive
...                 unchanged (escaping of | and \\, trailing whitespace).
...                 With optimize_pabot=Atomic the worker sets the suite metadata "DataDriver"
...                 like DataDriver 1.11.2 did.
Metadata            Expected Test Count    2
Library             dynamic_tests_handover.py


*** Test Cases ***
Test Names Survive The Hand Over To Pabot Workers
    @{names}=    Create List
    ...    Plain
    ...    Ends With Backslash \\
    ...    Ends With Escaped Pipe \\|
    ...    Pipe | Inside
    ...    Two Backslashes \\\\
    ...    Trailing Space${SPACE}
    FOR    ${name}    IN    @{names}
        ${received}=    Hand Over Test Names    ${name}
        Should Be Equal    ${received}    ${{['Suite.' + $name]}}
    END
    ${received}=    Hand Over Test Names    @{names}
    Should Be Equal    ${received}    ${{['Suite.' + n for n in $names]}}

Atomic Worker Gets DYNAMICTEST For The Suite Metadata
    ${variables}=    Atomic Worker Variables    My Test${SPACE}
    Should Contain    ${variables}    DYNAMICTEST:Suite.My Test${SPACE}
