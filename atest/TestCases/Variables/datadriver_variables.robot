*** Settings ***
Documentation       @{DataDriver_DATA_LIST}, &{DataDriver_DATA_DICT} and &{DataDriver_TEST_DATA}
...                 are available in Suite Setup, Test Setup and in the test.
Metadata            Expected Test Count    3
Library             DataDriver    encoding=utf_8
Library             Collections

Suite Setup         Check Suite Variables
Test Setup          Check Test Variables
Test Template       Check Data


*** Test Cases ***
Template ${a}    x


*** Keywords ***
Check Suite Variables
    ${pabot}=    Get Variable Value    ${PABOTQUEUEINDEX}    ${None}
    # with pabot --testlevelsplit only the tests of this process are in the list
    IF    $pabot is None
        Length Should Be    ${DataDriver_DATA_LIST}    3
        Should Be Equal    ${{[d.test_case_name for d in $DataDriver_DATA_LIST]}}    ${{['First', 'Second', 'Third']}}
    END
    FOR    ${data}    IN    @{DataDriver_DATA_LIST}
        Should Be Equal    ${DataDriver_DATA_DICT}[${data.test_case_name}]    ${data}
    END

Check Test Variables
    Should Be Equal    ${DataDriver_TEST_DATA.test_case_name}    ${TEST_NAME}
    Dictionary Should Contain Key    ${DataDriver_TEST_DATA.arguments}    \${unused}
    Should Be Equal    ${DataDriver_TEST_DATA.documentation}    ${TEST_DOCUMENTATION}

Check Data
    [Arguments]    ${a}
    Should Be Equal    ${DataDriver_TEST_DATA.arguments}[\${a}]    ${a}
    Should Be Equal    ${DataDriver_TEST_DATA.arguments}[\${unused}]    u${a}
    Should Be Equal    ${DataDriver_DATA_DICT}[${TEST_NAME}]    ${DataDriver_TEST_DATA}
