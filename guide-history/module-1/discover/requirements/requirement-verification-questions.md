**Question 1: Response content handling**

[Answer]: A) Return an empty string `""` if Gemini returns no text. Do not treat an empty response as a failure.

**Question 2: Error types to retry**

[Answer]: A) Retry any exception raised by the Gemini API call. Make at most 3 attempts in total, waiting 1 second before the second attempt and 2 seconds before the third attempt. Use exponential backoff.

**Question 3: Duration measurement scope**

[Answer]: A) Measure total elapsed time, including all retry attempts and waiting periods. Start the timer before the first attempt.

**Question 4: GeminiAPIError message content**

[Answer]: A) Raise `GeminiAPIError` with a short message such as "Failed to reach Gemini after 3 attempts". The existing `handler.py` will convert it into a friendly user-facing reply. Do not log the API key or sensitive settings.

**Additional requirements:**

- Read actual token counts from Gemini's response `usage_metadata`. Never estimate or calculate token counts manually.
- Map `prompt_token_count` to `input_tokens`.
- Map `candidates_token_count` to `output_tokens`.
- Map `total_token_count` to `total_tokens`.
- If `usage_metadata` is missing, do not invent token counts or add special fallback behavior.
- Do not add extra logging. Preserve the existing `@traceable` decorator.
- Read the API key using `os.getenv("GEMINI_API_KEY")`. Keep the key in `.env`. Never print, log, open, or write the key or sensitive settings.
- Preserve all existing library versions and locked tests.