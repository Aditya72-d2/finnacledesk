# Code Generation Plan - Module 1

## Steps

### Step 1: Create the retry-decorated helper function
- [x] Add `_call_gemini_with_retry(message_text, system_instruction)` helper function above `call_gemini()`
- [x] Decorate it with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))`
- [x] Inside the helper:
  - Create `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
  - Create `config = types.GenerateContentConfig(system_instruction=system_instruction)`
  - Call `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=config)`
  - Return the raw response object
- [x] This helper will automatically retry on any exception, up to 3 attempts with exponential backoff

### Step 2: Implement the main call_gemini() function body
- [x] Remove the `raise NotImplementedError(...)` line
- [x] Start duration timer: `start_time = time.time()`
- [x] Wrap the helper call in try/except to catch `RetryError` from tenacity
- [x] In the try block, call `response = _call_gemini_with_retry(message_text, system_instruction)`
- [x] In the except block for `RetryError`, raise `GeminiAPIError("Gemini API unavailable after 3 attempts")`

### Step 3: Extract and handle the response
- [x] After successful helper call, extract text: `reply_text = response.text if response.text else ""`
- [x] This handles None or missing text without retrying (happens after successful API call)

### Step 4: Extract token counts from usage_metadata
- [x] Read `usage = response.usage_metadata`
- [x] Create usage dict: `{"input_tokens": usage.prompt_token_count, "output_tokens": usage.candidates_token_count, "total_tokens": usage.total_token_count}`
- [x] These are the real counts from Gemini, never estimated

### Step 5: Calculate duration and return result
- [x] Calculate elapsed time: `duration = time.time() - start_time`
- [x] Return dict with three keys: `{"reply": reply_text, "usage_metadata": usage_dict, "duration": duration}`
- [x] The @traceable decorator (unchanged) will capture this for LangSmith

### Step 6: Run all tests
- [ ] Run `uv run pytest tests/test_module1.py` and verify all 6 tests pass (live test skipped)
- [ ] Check that test output shows "6 passed, 1 skipped"
- [ ] If any test fails, review the error and fix the implementation

### Step 7: Test with real Gemini API
- [ ] Run `uv run ask.py "What is FinnacleDesk?" --as E012`
- [ ] Verify the JSON output includes:
  - `"reply"` with actual text from Gemini
  - `"usage"` with `input_tokens`, `output_tokens`, `total_tokens` all > 0
  - `"steps"` showing the AI call
- [ ] This confirms the real API integration works

### Step 8: Run validation checks
- [ ] Run `uv run check.py`
- [ ] Verify all 7 checks pass:
  - Environment Settings
  - Chat Page (GET /)
  - Employees Endpoint (GET /api/employees)
  - Chat Endpoint (POST /api/chat)
  - Gemini API
  - LangSmith Tracing
  - Handler Function
- [ ] The output should end with "✓ All checks passed! FinnacleDesk is ready to use."

## Implementation Notes

**Why a helper function?**
The `@retry` decorator from tenacity needs to wrap the actual API call. If we put it directly on `call_gemini()`, we can't measure the total duration (including retries) or catch `RetryError` to convert it. By using a helper, we keep the retry logic separate from timing and error conversion.

**Error flow:**
1. Helper raises exception → tenacity retries (up to 3 times)
2. After 3 failures, tenacity raises `RetryError`
3. Main function catches `RetryError` → raises `GeminiAPIError`
4. Handler catches `GeminiAPIError` → returns friendly message to employee

**Token counts:**
The counts come from `response.usage_metadata`, which is Gemini's actual billing data. We map them to our dict keys: `prompt_token_count` → `input_tokens`, `candidates_token_count` → `output_tokens`, `total_token_count` → `total_tokens`.

**Duration measurement:**
Timer starts before calling the helper, so it includes all 3 attempts if they happen, plus the waits between them (1 second, then 2 seconds). This gives the true wait time the employee experienced.
