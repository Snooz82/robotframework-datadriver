*** Settings ***
Documentation       handle_template_tags=DefaultTags
...                 The template test has the tags tmpl_a and tmpl_b, the suite adds suite_tag.
...                 Column @{default} of template_tags.csv contains the expected tags of each test.
...                 Row Without Tags has an empty [Tags] cell and gets the template tags:
...                 https://github.com/Snooz82/robotframework-datadriver/issues/119
Metadata            Expected Test Count    3
Library             DataDriver    file=template_tags.csv    encoding=utf_8    handle_template_tags=DefaultTags

Test Tags           suite_tag
Test Template       Tags Should Match


*** Test Cases ***
Template Test
    [Tags]    tmpl_a    tmpl_b
    x    x    x    x


*** Keywords ***
Tags Should Match
    [Arguments]    ${force}    ${unset}    ${default}    ${notags}
    ${expected}=    Evaluate    sorted($default)
    ${actual}=    Evaluate    sorted(str(tag) for tag in $TEST_TAGS if str(tag) != 'failing')
    Should Be Equal    ${actual}    ${expected}
