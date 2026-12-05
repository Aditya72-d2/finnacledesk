# Execution Plan - Module 1

## Files to Change

### 1. `gemini_client.py` (modify)
**What:** Fill the body of `call_gemini(message_text, system_instruction)` function.

**Why:** This is the only application code that needs implementation. The function currently raises `NotImplementedError`.

**Changes:**
- Add a helper function decorated with `@retry` from tenacity to handle the actual API call with retry logic
- Implement duration measurement starting before the first API attempt
- Call the helper function and catch `RetryError` to convert it to `GeminiAPIError`
- Handle `None` or missing `response.text` by returning empty string
- Extract token counts from `response.usage_metadata`
- Return dict with `reply`, `usage_metadata`, and `duration`

### No other files change
All other files are given and working:
- `handler.py` - already calls `call_gemini()` and handles `GeminiAPIError`
- `main.py` - FastAPI server
- `ask.py` - CLI tool
- `check.py` - validation script
- `ui/` - web interface
- `tests/test_module1.py` - locked test file

## Tests to Write

No additional tests required. The module uses `tests/test_module1.py` which is locked and already complete with:
- `test_it_returns_the_answer()` - verifies reply text
- `test_it_returns_the_real_token_counts()` - verifies token counts match response
- `test_it_sends_the_question_and_the_instruction()` - verifies correct API call
- `test_it_reports_how_long_the_call_took()` - verifies duration is present
- `test_a_failure_is_retried()` - verifies retry on failure
- `test_it_gives_up_after_three_attempts()` - verifies 3-attempt limit
- `test_live_gemini_answers()` - live test (skipped unless `RUN_LIVE=1`)

## What We Will Not Do

1. **Modify any given files** - `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, `pyproject.toml` remain unchanged
2. **Change the locked test file** - `tests/test_module1.py` is not modified
3. **Add extra features** - no logging beyond what's already in place, no additional error handling beyond requirements
4. **Modify imports or constants** - `MODEL_NAME`, `GeminiAPIError`, `@traceable` decorator, and all imports stay as given
5. **Write additional test files** - the locked test file is comprehensive for this module

## Implementation Approach

The implementation will use a two-function pattern:

1. **Main function `call_gemini()`** (the existing signature):
   - Start duration timer with `time.time()`
   - Wrap the API call in try/except to catch `RetryError`
   - Call helper function that does the actual work
   - Convert `RetryError` to `GeminiAPIError`
   - Calculate duration
   - Return the result dict

2. **Helper function** (new, decorated with `@retry`):
   - Create `genai.Client` with API key from environment
   - Call `client.models.generate_content()` with `MODEL_NAME`, message, and system instruction
   - Extract response text (or empty string if None)
   - Extract token counts from `usage_metadata`
   - Return dict with response data

This separation allows tenacity's retry decorator to work on the helper while the main function handles timing and error conversion.

## Verification Steps

1. Run `uv run pytest tests/test_module1.py` - all tests pass (live test skipped)
2. Run `uv run ask.py "What is FinnacleDesk?" --as E012` - prints reply with real token counts
3. Run `uv run check.py` - all checks pass
