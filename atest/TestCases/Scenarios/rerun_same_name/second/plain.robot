*** Settings ***
Documentation       A suite without DataDriver, same names as in the other folder.
...                 Only 'Test 2' of first/plain.robot fails (unless ${FIXED} is True).
...                 Run by run_atest.py scenario rerunfailed_same_name.
Metadata            Expected Test Count    2

Test Tags           scenario


*** Variables ***
${FIXED}            False


*** Test Cases ***
Test 1
    No Operation

Test 2
    IF    False and not ${FIXED}    Fail    planned failure
