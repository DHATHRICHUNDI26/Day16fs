# Activity 1 – Cross-functional Collaboration with AI Assistance

## Shared QA Collaboration Artifact

### 1. Project Information

| Item | Details |
|---|---|
| Project | Tasks API |
| Activity | Activity 1 – Cross-functional Collaboration with AI Assistance |
| Environment | Windows 11, Python 3.11 |
| Backend framework | FastAPI |
| Testing tools | Swagger UI, pytest, Playwright |
| Developer role | Developer |
| QA role | QA |

### 2. Activity Objective

The objective was to collaborate across development and QA responsibilities to test the Tasks API, identify defects, report findings, implement necessary fixes, and verify the fixes through retesting and automated tests.

### 3. Exploratory Testing

Five exploratory test charters were completed.

| Charter | Testing Area | Test IDs | Outcome |
|---|---|---|---|
| Charter 1 | Task Creation | TC-01 to TC-03 | BUG-001 identified, fixed and retested |
| Charter 2 | Task Retrieval | TC-06 to TC-08 | All passed |
| Charter 3 | Task Updates | TC-09 to TC-11 | All passed |
| Charter 4 | Authentication and Authorization | TC-12 to TC-14 | All passed against the clarified requirement |
| Charter 5 | AI Task Summarization | TC-15 to TC-17 | Basic functionality passed; one quality observation |

The detailed exploratory scenarios and results are documented in the individual test charters.

### 4. Defect Identification and Resolution

#### BUG-001 – Empty Task Title Accepted

- Module: Task Creation
- Initial result: API accepted an empty title and created task ID 4.
- Expected result: Empty task titles should be rejected.
- Fix: Added a Pydantic field validator in `app/schemas.py`.
- Retest: Empty title returned HTTP 422; valid title returned HTTP 200.
- Final status: Fixed – Retested – PASS.

#### BUG-002 – Invalid Token Returns HTTP 403

- Module: Authentication and Authorization
- Observation: Invalid token returned HTTP 403 Forbidden.
- Requirement: Invalid tokens must be rejected.
- Result: The API correctly rejected the invalid token.
- Final status: Closed – Not a Defect.

#### OBS-003 – AI Summary Quality

- Module: AI Task Summarization
- Observation: The returned summary resembled the beginning of the submitted input.
- Finding: The current implementation uses a placeholder summarization function.
- Final status: Observation – Requires further investigation.

### 5. Regression Testing

After fixing BUG-001, the existing backend tests were executed.

**Command:**
`pytest -v tests/test_tasks.py`

| Result | Count |
|---|---:|
| Total tests | 8 |
| Passed | 8 |
| Failed | 0 |
| Warnings | 1 |
| Execution time | 1.88 seconds |

**Conclusion:** All eight existing automated tests passed after the validation fix.

### 6. Playwright Automated API Testing

**Command:**
`pytest -v tests/test_api.py`

| Automated test | Result |
|---|---|
| test_create_and_retrieve_task | PASS |
| test_authentication_rejects_invalid_requests | PASS |
| test_update_and_delete_task | PASS |

**Execution summary:**

- Total tests: 3
- Passed: 3
- Failed: 0
- Execution time: 11.45 seconds

**Conclusion:** All three Playwright automated API tests passed successfully.

### 7. QA and Developer Collaboration

The QA responsibilities involved exploring the API through Swagger UI, testing valid and invalid inputs, recording actual results, identifying defects, and documenting observations.

The Developer responsibilities involved reviewing reported defects, investigating their causes, implementing the confirmed BUG-001 validation fix, and supporting retesting.

The defect report was used to record the issue, expected and actual behavior, evidence, status, and resolution.

### 8. Five-Line Learning Note

1. Exploratory testing helps identify unexpected application behavior beyond predefined test cases.
2. Clear defect reports help developers understand and reproduce issues.
3. Expected results must be based on confirmed requirements rather than assumptions.
4. Regression testing verifies that a new fix does not break existing functionality.
5. Automated testing improves repeatability and confidence in API behavior.

### 9. Overall Conclusion

Five exploratory test charters were completed, one confirmed defect was fixed and retested, and one potential issue was closed as not a defect after requirement clarification. One summarization-quality observation remains documented for further investigation.

All eight existing backend regression tests and all three Playwright automated API tests passed.

The activity demonstrated the importance of communication between QA and development responsibilities, accurate defect reporting, requirement clarification, and retesting after code changes.