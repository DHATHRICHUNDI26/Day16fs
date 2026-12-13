# Defect Report – Tasks API

**Project:** Activity 1 – Cross-functional Collaboration with AI Assistance

**Environment:** Windows 11, FastAPI, Python 3.11

**Testing Method:** Swagger Exploratory Testing

---

## BUG-001 – Empty Task Title Accepted

**Module:** Task Creation

**Severity:** Medium (provisional)

**Steps to Reproduce:**
1. Open Swagger UI.
2. Authorize using the valid Bearer token.
3. Open POST `/tasks`.
4. Submit a task with an empty title.
5. Execute the request.

**Expected Result:** API should reject an empty title if task titles are required to contain text.

**Actual Result:** API returned HTTP 200 and created a task with an empty title.

**Evidence:** Task ID 4 was created with `"title": ""`.

**Status:** Open – Pending requirement confirmation.

**Reported By:** QA Role

**Assigned To:** Developer Role

**Resolution:** Pending.

---

## BUG-002 – Invalid Token Returns HTTP 403 Instead of HTTP 401

**Module:** Authentication and Authorization

**Severity:** Medium (provisional)

**Steps to Reproduce:**
1. Open Swagger UI.
2. Click Authorize.
3. Enter an invalid Bearer token (`wrong-secret`).
4. Execute GET `/tasks`.

**Expected Result:** HTTP 401 Unauthorized for invalid authentication credentials, subject to the API authentication requirements.

**Actual Result:** API returned HTTP 403 Forbidden with the message `"Invalid token"`.

**Evidence:** Swagger response showed HTTP 403 and `{"detail": "Invalid token"}`.

**Status:** Open – Pending requirement confirmation.

**Reported By:** QA Role

**Assigned To:** Developer Role

**Resolution:** Pending.

---

## OBS-003 – AI Summary Quality Requires Investigation

**Module:** AI Task Summarization

**Severity:** Not assigned – Observation, not a confirmed defect.

**Steps to Reproduce:**
1. Open Swagger UI.
2. Open POST `/summarize`.
3. Enter a longer plain-text description.
4. Execute the request.

**Expected Result:** The endpoint should generate a concise summary that captures the important information.

**Actual Result:** HTTP 200 was returned, but the summary appeared to repeat the beginning of the original input.

**Evidence:** Swagger returned a summary field containing text similar to the original input.

**Status:** Requires further investigation.

**Reported By:** QA Role

**Assigned To:** Developer Role

**Resolution:** Pending investigation.

---

## Overall Defect Summary

| ID | Finding | Status |
|---|---|---|
| BUG-001 | Empty task title accepted | Open |
| BUG-002 | Invalid token returns HTTP 403 | Open |
| OBS-003 | AI summary quality | Investigation required |
**Status:** Fixed – Retested – PASS

**Resolution:**
Added a Pydantic field validator in `app/schemas.py` to reject empty and whitespace-only task titles.

**Retesting Results:**

| Test | Expected | Actual | Result |
|---|---|---|---|
| Empty title | HTTP 422 | HTTP 422 | PASS |
| Valid title | HTTP 200 | HTTP 200 | PASS |

**Conclusion:** BUG-001 has been successfully fixed and retested.
### BUG-001 – Regression Testing

**Purpose:** Verify that fixing empty task-title validation did not affect existing API functionality.

**Command executed:**
`pytest -v tests/test_tasks.py`

**Results:**
- Total tests: 8
- Passed: 8
- Failed: 0
- Warnings: 1
- Execution time: 1.88 seconds

**Conclusion:** All eight existing automated tests passed after the BUG-001 fix. Existing task operations, authentication tests, and mocked AI summarization functionality remained operational.
BUG-002: Change status to Closed – Not a Defect.



Reason: The activity requires invalid tokens to be rejected; it does not specify that the response must be HTTP 401. HTTP 403 correctly rejects the invalid token.