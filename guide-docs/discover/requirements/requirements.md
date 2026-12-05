# Requirements - Module 1: The Gemini Call

## Goal
Implement `call_gemini(message_text, system_instruction)` to connect FinnacleDesk to Google's Gemini API with automatic retry on failure and accurate token tracking for cost reporting.

## Functional Requirements

### FR1: Gemini API Integration
**Requirement:** Call Gemini using the official `google-genai` SDK with the provided message and system instruction.

**Implementation:** 
- Create a client with `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- Call `client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`
- Extract the response text (or empty string `""` if none)

**Test:** `test_it_returns_the_answer` verifies the function returns the response text in a `reply` field. `test_it_sends_the_question_and_the_instruction` verifies the correct model, message, and system instruction are sent.

---

### FR2: Token Usage Tracking
**Requirement:** Report the exact token counts that Gemini charges, never estimated or invented values.

**Implementation:**
- Read `usage_metadata` from the response object
- Extract `prompt_token_count`, `candidates_token_count`, and `total_token_count`
- Map directly to: `{"input_tokens": ..., "output_tokens": ..., "total_tokens": ...}`

**Test:** `test_it_returns_the_real_token_counts` checks that the returned `usage_metadata` dict contains the exact values from the response (12, 5, 17 in the fake client).

---

### FR3: Call Duration Measurement
**Requirement:** Report how long the call took, including any retry attempts and wait periods.

**Implementation:**
- Record `start_time = time.perf_counter()` before the first attempt
- After success or final failure, calculate `duration = time.perf_counter() - start_time`
- Return duration in the `duration` field
- The timer must never restart between retry attempts

**Test:** `test_it_reports_how_long_the_call_took` verifies the duration is a number >= 0.

---

### FR4: Automatic Retry with Exponential Backoff
**Requirement:** Retry failed calls automatically, up to 3 attempts total, waiting longer between each attempt.

**Implementation:**
- Use tenacity's `@retry` decorator with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`
- Retry on all exceptions raised by `generate_content()`
- Wait pattern: first retry after ~1 second, second retry after ~2 seconds
- Use an inner function pattern to preserve timing across retries

**Test:** `test_a_failure_is_retried` verifies a single failure triggers one retry and succeeds on the second attempt. `test_it_gives_up_after_three_attempts` verifies exactly 3 attempts are made before giving up.

---

### FR5: Failure Handling
**Requirement:** After 3 failed attempts, raise `GeminiAPIError` with a short message.

**Implementation:**
- After all retry attempts fail, tenacity raises `RetryError`
- Catch `RetryError` explicitly and raise `GeminiAPIError("Gemini API unavailable after 3 attempts")`
- The handler catches this and shows a friendly message to the user

**Test:** `test_it_gives_up_after_three_attempts` verifies `GeminiAPIError` is raised after 3 failures.

---

## Guardrails

### G1: API Key Security
**What must never happen:** The API key must never be printed to console, logged to files, or written to any file.

**How the code enforces it:** 
- The key is read only via `os.getenv("GEMINI_API_KEY")` from `.env`
- No logging of the key value
- The key is passed directly to the Gemini client without echoing

**Test:** Manual check at Finish stage: `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` finds no keys in staged files.

---

### G2: LangSmith Integration Preservation
**What must never happen:** The `@traceable` decorator must not be removed or modified, as it's how LangSmith tracks costs.

**How the code enforces it:**
- Leave the decorator line as-is
- Ensure the return dict includes `usage_metadata` with the token counts

**Test:** Visual inspection confirms the `@traceable` line remains unchanged.

---

### G3: No Token Estimation
**What must never happen:** Token counts must never be estimated, calculated, or invented—only real values from Gemini's response.

**How the code enforces it:**
- Read counts directly from `response.usage_metadata`
- Map directly: `prompt_token_count` → `input_tokens`, `candidates_token_count` → `output_tokens`, `total_token_count` → `total_tokens`
- No fallback values or calculations

**Test:** `test_it_returns_the_real_token_counts` verifies the exact values from the response are returned.

---

## Success Criteria
Module 1 is complete when:
1. `uv run pytest tests/test_module1.py` passes all tests (live test skipped)
2. `uv run ask.py "What is FinnacleDesk?" --as E012` prints a reply with real token counts > 0
3. `uv run check.py` passes every line
