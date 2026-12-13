# Exploratory Test Charters – Tasks API

**Application:** FastAPI Tasks API  
**Backend Location:** D:\fs\fs_08\activity1  
**Testing Location:** D:\fs\fs_08\Lab1

### Charter 1: Task Creation
**Mission:** Explore whether users can successfully create tasks.

- Submit valid task details.
- Try creating a task with missing required fields.
- Try submitting empty values.
- Check whether the API returns appropriate status codes and responses.

**Expected outcome:** Valid tasks should be created, and invalid requests should be handled appropriately.

### Charter 2: Task Retrieval
**Mission:** Explore how the API retrieves task information.

- Retrieve all tasks.
- Retrieve an existing task using its ID.
- Retrieve a task using a nonexistent ID.
- Check the returned task details.

**Expected outcome:** Existing tasks should be returned correctly, and nonexistent tasks should produce an appropriate response.

### Charter 3: Task Updates
**Mission:** Explore whether existing tasks can be updated correctly.

- Update an existing task.
- Update individual task fields.
- Submit invalid update data.
- Try updating a nonexistent task.

**Expected outcome:** Valid updates should be saved, and invalid updates should be handled appropriately.

### Charter 4: Authentication and Authorization
**Mission:** Explore how the API handles authenticated and unauthenticated requests.

- Access a protected endpoint without a token.
- Access it with an invalid token.
- Access it with a valid token.
- Check whether unauthorized requests are rejected.

**Expected outcome:** Protected endpoints should enforce the configured authentication rules.

### Charter 5: Task Summarization
**Mission:** Explore the AI-powered task summarization functionality.

- Submit valid task information for summarization.
- Try empty input.
- Try unusually long input.
- Observe how the API handles AI service failures.

**Expected outcome:** The API should return an appropriate summary for valid input and handle invalid input or AI failures gracefully.

---

**Tester:** QA role 
**Status:** Planned