# Requirements - Module 1: The Gemini Call

## Goal

Implement `call_gemini(message_text, system_instruction)` in `gemini_client.py` to send a question to Google's Gemini API and return the answer with accurate token usage data. The function must handle temporary API failures by retrying, and must report the real token counts that Gemini charges, so FinnacleDesk can track costs and show employees how long each answer took.

## Functional Requirements

### FR1: Call Gemini and return the response
**What:** The function creates a Gemini client using the API key from the environment, sends the message text and system instruction to the model specified in `MODEL_NAME` constant (never hardcoded), and returns the answer text.

**How it's tested:** `test_it_returns_the_answer()` checks that the reply field contains Gemini's response text. `test_it_sends_the_question_and_the_instruction()` verifies the correct model (using `MODEL_NAME`), message, and system instruction are sent.

### FR2: Return real token counts, never estimated
**What:** The function reads `prompt_token_count`, `candidates_token_count`, and `total_token_count` from the response's `usage_metadata` and returns them as `input_tokens`, `output_tokens`, and `total_tokens`. These numbers come directly from Gemini's billing data, never from estimation or calculation.

**How it's tested:** `test_it_returns_the_real_token_counts()` verifies the returned usage_metadata matches the counts in the response object (12 input, 5 output, 17 total in the fake client).

### FR3: Measure and return call duration
**What:** The function starts a timer before the first API attempt and measures the total elapsed time to successful return, including all retry attempts and waits between them. The duration is returned in seconds as `duration`.

**How it's tested:** `test_it_reports_how_long_the_call_took()` checks that duration is a number >= 0.

### FR4: Retry failed calls with exponential backoff
**What:** If the API call raises any exception, retry up to 3 attempts total, waiting 1 second before the second attempt and 2 seconds before the third (exponential backoff with multiplier=1, min=1, max=4). If a retry succeeds, return normally. If all 3 attempts fail, tenacity raises `RetryError`, which must be caught and converted into `GeminiAPIError`.

**How it's tested:** `test_a_failure_is_retried()` injects one failure then success, expecting 2 calls total. `test_it_gives_up_after_three_attempts()` injects 5 failures and verifies exactly 3 calls are made before raising `GeminiAPIError`.

### FR5: Handle empty responses
**What:** If Gemini returns a response but `response.text` is None or empty, treat this as success (not an error), return an empty string `""` in the reply field, and include the token counts. Do not retry. This check happens after a successful API call, not during the retry logic.

**How it's tested:** The function must return a dict with `reply` as a string. The fake Gemini in tests always returns "Hello from Gemini.", but the real implementation must handle `None` or missing `text` by returning `""` without triggering a retry.

### FR6: Raise GeminiAPIError after exhausting retries
**What:** After 3 failed attempts, tenacity raises `RetryError`. Catch this exception and convert it into `GeminiAPIError("Gemini API unavailable after 3 attempts")`. The handler catches this and shows the employee a friendly message.

**How it's tested:** `test_it_gives_up_after_three_attempts()` expects `GeminiAPIError` to be raised after exactly 3 attempts.

## Guardrails

### G1: The API key never leaves `.env`
**What must never happen:** The Gemini API key must never be printed, logged, written to a file, or included in error messages.

**How code enforces it:** The key is read with `os.getenv("GEMINI_API_KEY")` and passed directly to `genai.Client()`. No logging or print statements touch the key. The finish checklist includes a grep command that searches staged files for API key patterns and must find nothing.

### G2: The `@traceable` decorator and MODEL_NAME stay unchanged
**What must never happen:** The LangSmith tracing line must not be removed or modified, as it records tokens and cost for every call. The `MODEL_NAME` constant must be used as-is; never hardcode the model name string.

**How code enforces it:** The only change to `gemini_client.py` is filling the body of `call_gemini()`. The imports, `MODEL_NAME`, `GeminiAPIError`, and `@traceable` line are given and remain unchanged. The function passes `model=MODEL_NAME` to the API call.

### G3: Token counts are always real, never estimated
**What must never happen:** The function must never calculate, estimate, or hardcode token counts. All counts must come from `response.usage_metadata`.

**How code enforces it:** The return statement reads `usage_metadata.prompt_token_count`, `usage_metadata.candidates_token_count`, and `usage_metadata.total_token_count` directly from the response object. No arithmetic is performed on these values.

## Return Value Structure

The function returns a dict with three keys:
- `reply` (str): The response text, or `""` if none
- `usage_metadata` (dict): `{"input_tokens": int, "output_tokens": int, "total_tokens": int}`
- `duration` (float): Total seconds elapsed, including retries and waits

## Dependencies

- `genai.Client` from `google-genai` package
- `types.GenerateContentConfig` from `google.genai`
- `@retry` decorator from `tenacity` with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`
- `time` module for duration measurement
- `os.getenv` to read the API key from environment

All imports are already present in `gemini_client.py`.
