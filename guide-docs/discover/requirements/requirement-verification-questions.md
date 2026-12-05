# Requirements Verification Questions - Module 1

Before writing the requirements, I need to clarify a few technical details about how `call_gemini()` should behave.

---

## Question 1: Retry behavior on empty response
When Gemini returns a response object but `response.text` is empty or None, should this count as a successful call (no retry) or a failure (retry)?

**Options:**
- A. Treat as success - return empty string in "reply" field
- B. Treat as failure - retry up to 3 times
- C. Treat as success but log a warning
- D. Other (please describe)

**Recommended:** A
**Reason:** The test expects `result["reply"]` to handle empty responses. An empty response from Gemini is not an API error; it's a valid answer (the model chose not to generate text). Retrying won't change that.

[Answer]: A. Treat as success – return an empty string (`""`) in the `reply` field. Do not retry when Gemini returns an empty or `None` response.

---

## Question 2: What exceptions trigger a retry?
Which exceptions should cause a retry?

**Options:**
- A. All exceptions (any error during the call)
- B. Only network/API errors (not programming errors like TypeError, AttributeError)
- C. Any exception from `generate_content()`, but not from our own code
- D. Other (please describe)

**Recommended:** A
**Reason:** The test injects `RuntimeError("503 The model is overloaded")` to simulate failures. The retry decorator should catch all exceptions from the Gemini call attempt. If our own code has a bug (wrong attribute access), that should surface during testing, not be hidden by retries.

[Answer]: A. Retry any exception raised during the Gemini API call. Make at most 3 attempts in total, waiting 1 second and then 2 seconds between attempts (exponential backoff).

---

## Question 3: Duration measurement
Should `duration` include only the successful call's time, or the total time including all retries and waits?

**Options:**
- A. Total time from function entry to successful return (includes retries and waits)
- B. Only the final successful call's duration
- C. Sum of all attempt durations (excluding waits between retries)
- D. Other (please describe)

**Recommended:** A
**Reason:** The desk needs to report the actual elapsed time the employee waited. If Gemini is slow and we retry twice, that total wait matters for monitoring and user experience.

[Answer]: A. Measure the total elapsed time from function entry to successful return, including all API attempts and the waits between retries.

---

## Question 4: GeminiAPIError message
After 3 failed attempts, what message should `GeminiAPIError` contain?

**Options:**
- A. Generic: "Gemini API unavailable after 3 attempts"
- B. Include the last exception's message: "Gemini API failed: {last_error}"
- C. Count-focused: "Failed after 3 retries"
- D. Other (please describe)

**Recommended:** A
**Reason:** The error message goes into logs (the handler catches it). A clear, consistent message helps debugging. We don't need to expose Gemini's internal error text to employees; the handler already provides a friendly reply.

[Answer]: A. Raise `GeminiAPIError` with the generic message: `"Gemini API unavailable after 3 attempts"`. Do not expose internal API errors or sensitive configuration details.

---

## Question 5: Response field when no text
If `response.text` is None or missing, what should the "reply" field contain?

**Options:**
- A. Empty string: ""
- B. None (null in JSON)
- C. A placeholder message: "(no response)"
- D. Other (please describe)

**Recommended:** A
**Reason:** The docstring says `reply: the answer's text ("" if there is none)`. The handler expects a string it can display. Empty string is clearer than None for a "no content" response.

[Answer]: A. Return an empty string (`""`) if `response.text` is `None` or missing. The `reply` field must always contain a string.

---

## Assumptions

Based on the given files and tests, I am assuming:

1. **The API key is always present in `.env` during normal operation.** The function does not need to validate or provide a helpful error if `GEMINI_API_KEY` is missing; that's checked by `check.py` before the desk runs.

2. **The `@traceable` decorator does not interfere with exceptions.** When we raise `GeminiAPIError`, it will propagate to the handler even though the function is wrapped with `@traceable`.

3. **Token counts are always present in successful responses.** When Gemini returns successfully, `response.usage_metadata` will have `prompt_token_count`, `candidates_token_count`, and `total_token_count`. We don't need to handle missing metadata.

4. **The retry waits are acceptable for a local desk.** A total wait of up to ~7 seconds (1s + 2s + 4s) across 3 attempts is fine for an employee using the help desk; we don't need a faster failure mode or timeout per attempt.

5. **LangSmith tracing metadata is read from the return dict automatically.** The `@traceable` decorator with `metadata={"ls_provider": "google_genai", ...}` will capture the token counts from the `usage_metadata` field we return, without us needing to manually log to LangSmith.

6. **No logging of sensitive data is needed inside `call_gemini()`.** The existing logger setup in `gemini_client.py` already suppresses httpx/httpcore noise. We can log start and success/failure at INFO level, but we don't need to log the message text or response content (privacy concern).

Assumption review: Yes, assumptions 1–5 are acceptable for this module. For assumption 6, no extra logging is needed; do not log the API key, message text, response content, or sensitive configuration. Keep the existing `@traceable` decorator unchanged. Token counts must be read directly from `response.usage_metadata` (`prompt_token_count`, `candidates_token_count`, and `total_token_count`), never estimated. Retry at most 3 times total, waiting 1 second and then 2 seconds; after the final failure, raise `GeminiAPIError`.

