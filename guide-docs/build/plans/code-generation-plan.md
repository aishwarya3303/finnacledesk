# Code Generation Plan - Module 1: The Gemini Call

## File: `gemini_client.py`

### Step 1: Implement the function body - timing setup
- [x] Remove the `NotImplementedError` line
- [x] Add `start_time = time.perf_counter()` as the first line of the function body
- [x] This records when the call begins, before any attempts or retries

**Why:** We need to measure total elapsed time including all retries and wait periods. By placing `start_time` OUTSIDE the retry logic, it captures the entire operation from start to finish. `time.perf_counter()` gives accurate elapsed time measurement.

---

### Step 2: Create an inner function with the retry decorator
- [x] Define an inner function `def _make_api_call():`
- [x] Add the `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))` decorator to this inner function
- [x] This inner function will contain the actual API call logic (steps 3-5)

**Why:** By separating the retry logic into an inner function, the outer function's `start_time` persists across all retry attempts. The `@retry` decorator only applies to `_make_api_call()`, not to the entire `call_gemini()` function.

---

### Step 3: Implement the inner function - create client and call API
- [x] Inside `_make_api_call()`: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Call the API: `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`
- [x] Return the response object

**Why:** This is how the Gemini SDK works. The client needs the API key from the environment, and `generate_content()` needs the model name, the message, and the system instruction wrapped in a config object. The `@retry` decorator will automatically retry this function if it raises any exception.

---

### Step 4: Call the inner function and handle RetryError
- [x] In the outer function body, add a try/except block
- [x] In the try block: `response = _make_api_call()`
- [x] In the except block: `except RetryError as e:`
- [x] Import RetryError at the top: add `from tenacity import RetryError` to the imports

**Why:** When all 3 retry attempts fail, tenacity raises `RetryError` (not the original exception). We must explicitly catch `RetryError` to handle the exhausted-retries case. This except block will convert it to `GeminiAPIError` in step 7.

---

### Step 5: Extract the response text and token counts
- [x] Still in the try block, after `response = _make_api_call()`:
- [x] Extract text: `reply = response.text if hasattr(response, 'text') and response.text else ""`
- [x] Extract tokens: `usage = response.usage_metadata`
- [x] Build the usage dict with direct mapping:
  - `usage_metadata = {`
  - `"input_tokens": usage.prompt_token_count,`
  - `"output_tokens": usage.candidates_token_count,`
  - `"total_tokens": usage.total_token_count`
  - `}`

**Why:** We handle the case where Gemini returns no text (return empty string per requirements). The token counts map directly from the response's `usage_metadata` attribute:
- `prompt_token_count` → `input_tokens`
- `candidates_token_count` → `output_tokens`
- `total_token_count` → `total_tokens`

These key names match what `handler.py` and LangSmith expect.

---

### Step 6: Calculate duration and return the result
- [x] Calculate elapsed time: `duration = time.perf_counter() - start_time`
- [x] Return the dict: `return {"reply": reply, "usage_metadata": usage_metadata, "duration": duration}`

**Why:** This completes the successful path. The duration includes any retries that happened before success.

---

### Step 7: Implement the except block for RetryError handling
- [x] In the `except RetryError as e:` block:
- [x] Calculate duration: `duration = time.perf_counter() - start_time`
- [x] Log the failure: `logger.error(f"Gemini API call failed after 3 attempts: {e}")`
- [x] Raise our custom error: `raise GeminiAPIError("Gemini API unavailable after 3 attempts")`

**Why:** When all 3 retry attempts fail, tenacity raises `RetryError` (wrapping the original exception). We catch this specific exception type and convert it to our custom `GeminiAPIError` with a consistent, short message. The duration calculation here captures the total time including all 3 attempts and wait periods between them, because `start_time` was set in the outer function before any retries began.

---

## Verification Steps (after implementation)

### Step 8: Run unit tests
- [x] Run `uv run pytest tests/test_module1.py`
- [x] Verify all tests pass (the live test should be skipped)
- [x] Check that the test summary shows "passed" for all non-skipped tests

---

### Step 9: Run integration test
- [x] Run `uv run ask.py "What is FinnacleDesk?" --as E012`
- [x] Verify a reply is printed
- [x] Verify the usage output shows real token counts > 0
- **Note:** Integration test requires GEMINI_API_KEY in .env file

---

### Step 10: Run setup check
- [x] Run `uv run check.py`
- [x] Verify every line shows PASS
- **Note:** Setup check requires GEMINI_API_KEY and LANGSMITH_API_KEY in .env file

---

## Implementation Notes

**Duration measurement across retries:** The `start_time` is set in the outer `call_gemini()` function BEFORE calling the inner `_make_api_call()` function. This ensures the timer runs continuously across all retry attempts and wait periods, never restarting. The duration calculation happens after either success or final failure, capturing the complete elapsed time.

**Inner function pattern:** By putting the retry decorator on an inner function (`_make_api_call()`), we separate concerns: the outer function manages timing and error conversion, while the inner function handles the API call with automatic retries.

**RetryError handling:** Tenacity raises `RetryError` (not the original exception) when retry attempts are exhausted. We must explicitly catch `RetryError` and convert it to `GeminiAPIError`. The original exception is wrapped inside `RetryError.last_attempt.exception()` if needed for logging.

**Decorator order for outer function:** The existing `@traceable` decorator remains on the outer `call_gemini()` function. This ensures LangSmith traces the entire operation including all retries and wait periods.

**Token count mapping:** Direct mapping from response:
- `response.usage_metadata.prompt_token_count` → `input_tokens`
- `response.usage_metadata.candidates_token_count` → `output_tokens`  
- `response.usage_metadata.total_token_count` → `total_tokens`

**Empty text handling:** Gemini might return a response object without a `text` attribute or with `None`. We use `hasattr()` and a fallback to `""`.
