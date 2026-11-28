*** Settings ***
Documentation       3000 tests with long names from a PICT model (all combinations, /o:4).
...                 With pabot --testlevelsplit each worker gets the names of its tests in
...                 ${DYNAMICTESTS}, which is much longer than the Windows command line limit
...                 (32767 characters). This failed with "The command line is too long" when pabot
...                 passed the options on the command line instead of an argument file, and with
...                 a PermissionError on the .pictout file when workers ran pict at the same time
...                 (https://github.com/Snooz82/robotframework-datadriver/issues/116).
Metadata            Expected Test Count    3000
Library             DataDriver    many_tests_pict.pict    pict_options=/o:4

Suite Setup         Handover Is Longer Than The Windows Command Line Limit
Test Template       Check Combination


*** Test Cases ***
${Operation} a ${Object} on ${Platform} with locale ${Locale}: generated test with a long descriptive name


*** Keywords ***
Handover Is Longer Than The Windows Command Line Limit
    ${tests}=    Get Variable Value    ${DYNAMICTESTS}    ${EMPTY}
    IF    $tests
        Should Be True    len($tests) > 32767
        ...    The handover has only ${{len($tests)}} characters, the test does not prove anything.
    END

Check Combination
    [Arguments]    ${Operation}    ${Object}    ${Platform}    ${Locale}
    Should Contain    ${TEST NAME}    ${Operation} a ${Object} on ${Platform} with locale ${Locale}
