# Execution Plan - Module 1: The Gemini Call

## Scope
Fill the body of `call_gemini()` in `gemini_client.py`. All other files remain unchanged.

## Files to Change

### 1. `gemini_client.py`
**Current state:** The function signature, imports, `MODEL_NAME`, `GeminiAPIError`, and `@traceable` decorator are in place. The function body raises `NotImplementedError`.

**Changes needed:**
1. Add the `@retry` decorator from tenacity above the function (below the `@traceable` line) with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`
2. Implement the function body:
   - Record start time
   - Create Gemini client with API key from environment
   - Call `generate_content()` with model, contents, and config
   - Extract response text (or empty string if none)
   - Read token counts from `usage_metadata`
   - Calculate duration
   - Return dict with `reply`, `usage_metadata`, and `duration`
3. The retry logic handles exceptions automatically
4. If all retries fail, tenacity will raise the last exception; we'll catch that and raise `GeminiAPIError`

**Why this file:** This is the only deliverable for Module 1.

---

## Tests to Write

**No new test files needed.** The locked tests in `tests/test_module1.py` cover all requirements:
- `test_it_returns_the_answer` - verifies reply extraction
- `test_it_returns_the_real_token_counts` - verifies token tracking
- `test_it_sends_the_question_and_the_instruction` - verifies API call format
- `test_it_reports_how_long_the_call_took` - verifies duration measurement
- `test_a_failure_is_retried` - verifies retry on failure
- `test_it_gives_up_after_three_attempts` - verifies 3-attempt limit
- `test_live_gemini_answers` - manual verification with real API (skipped by default)

---

## Testing Approach

**Unit tests:** Run `uv run pytest tests/test_module1.py` after implementation. The tests use a fake Gemini client, so no API key is needed for automated testing.

**Integration test:** Run `uv run ask.py "What is FinnacleDesk?" --as E012` to verify the full flow with the real Gemini API.

**Setup validation:** Run `uv run check.py` to verify all dependencies and configuration are correct.

---

## What Will NOT Be Done

1. **No changes to handler.py** - It already catches `GeminiAPIError` and shows a friendly message
2. **No changes to test files** - `tests/test_module1.py` is locked
3. **No logging changes** - The existing logging configuration is sufficient
4. **No `.env` changes** - The key is already set up
5. **No new features** - Only the core retry and token tracking as specified
6. **No conversation history** - Module 1 uses only the current message (history comes in a later module)

---

## Implementation Order

1. Add `@retry` decorator to `call_gemini()`
2. Implement function body:
   - Start timing
   - Create client and call API
   - Extract response and tokens
   - Calculate duration
   - Return formatted dict
3. Add error handling to convert retry exhaustion into `GeminiAPIError`
4. Run all tests to verify
