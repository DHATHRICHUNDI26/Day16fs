\# AI-Assisted Refactoring – Day14Lab Backend



\## 1. Objective



Refactor the AI Ticket Triage service into smaller, maintainable functions while preserving its existing public behaviour.



The refactoring was performed exclusively in the Lab2 working copy. The original project was not modified.



\## 2. Scope



Refactored module:



`backend/ai\_service.py`



The API module `backend/main.py` was inspected and confirmed identical to the original implementation.



\## 3. Refactoring Changes



The AI service was separated into the following functions:



| Function | Responsibility |

|---|---|

| `create\_client()` | Lazily initializes the Gemini client. |

| `is\_retryable\_error()` | Determines whether an error can be retried. |

| `generate\_with\_retry()` | Executes Gemini requests with retry handling. |

| `load\_prompt()` | Loads the external prompt. |

| `prepare\_prompt()` | Prepares the ticket prompt and masks PII. |

| `parse\_response()` | Parses and validates the AI response. |

| `collect\_metrics()` | Collects token usage and latency metrics. |

| `generate\_triage()` | Coordinates the triage workflow. |



\## 4. Preserved Behaviour



The following public behaviour was preserved:



\- Public function signature: `generate\_triage(ticket)`.

\- Return structure: `(suggestion, metrics)`.

\- Gemini JSON response format.

\- `TriageSuggestion` response schema.

\- Temperature: 0.2.

\- Default model: `gemini-3.5-flash`.

\- Client timeout: 10 seconds.

\- Maximum retry attempts: 2.

\- Retry delay: 1 second.

\- Retry handling for HTTP 429, HTTP 5xx, and timeout errors.

\- PII masking for ticket subjects and descriptions.

\- Structured response parsing and JSON-text parsing.

\- Token usage and latency metrics.



\## 5. Intentional Internal Difference



The refactored implementation uses lazy Gemini client initialization.



In the original implementation, a missing API key could raise an error during module import.



In the refactored implementation, the API key is checked when the Gemini client is created.



This improves module import reliability and testability without changing the public `generate\_triage(ticket)` interface or API response contract.



\## 6. API Behaviour Verification



The original and refactored `backend/main.py` files were inspected and confirmed identical.



Verified endpoints:



\- `GET /`

\- `POST /triage`



The following behaviour remains unchanged:



\- Request schema.

\- Successful response structure.

\- Fallback response structure.

\- 20-second API timeout.

\- CORS configuration.



Fallback response:



```json

{

&#x20; "status": "fallback",

&#x20; "triage\_mode": "manual",

&#x20; "suggestion": null,

&#x20; "message": "AI triage is temporarily unavailable. Please classify the ticket manually.",

&#x20; "error\_type": "RuntimeError"

}

```



\## 7. Testing and Validation



AI service tests use mocked Gemini responses. No real Gemini API calls were required.



The AI service test suite contains 12 tests covering:



1\. Prompt PII masking.

2\. Successful triage.

3\. JSON response parsing.

4\. Invalid JSON rejection.

5\. Timeout retry classification.

6\. Non-retryable ValueError.

7\. Public return structure.

8\. Missing usage metadata.

9\. API error status classification.

10\. Non-retryable API errors.

11\. Actual retry execution using a mocked client.

12\. Gemini request configuration.



\### Complete Regression Results



Command:



```powershell

pytest -v tests

```



Result:



\*\*30 passed in 17.34 seconds.\*\*



\### Final Coverage Results



Command:



```powershell

pytest --cov=backend --cov-report=term-missing tests

```



| Module | Coverage |

|---|---:|

| `backend/ai\_service.py` | 92% |

| `backend/main.py` | 100% |

| `backend/pii\_masking.py` | 100% |

| `backend/schemas.py` | 100% |

| \*\*Total\*\* | \*\*96%\*\* |



Total statements: 98  

Missed statements: 4



The backend coverage requirement of at least 80% was successfully achieved.



\### Playwright E2E Results



Three end-to-end scenarios passed:



1\. Successful AI triage.

2\. AI unavailable – manual fallback.

3\. Invalid ticket validation.



Result: \*\*3 passed in 3.66 seconds\*\* (previously verified run).



\## 8. Conclusion



The AI Ticket Triage service was successfully refactored into smaller, maintainable functions.



The public API behaviour and function contract were preserved. The intentional lazy-initialization difference was documented.



All 30 regression tests passed, and final backend coverage reached 96%, exceeding the required 80%.



The AI-assisted refactoring and validation requirement is satisfied based on the recorded implementation and test evidence.



