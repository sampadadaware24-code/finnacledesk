# Execution Plan - Module 1: The Gemini Call

## Files to Change

### 1. `gemini_client.py` (modify)

**What:** Fill in the body of the `call_gemini()` function (currently just raises `NotImplementedError`).

**Changes:**
- Add a retry decorator using tenacity's `@retry` with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`
- Create the Gemini client using `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- Call `client.models.generate_content()` with the model name, message text, and config with system instruction
- Extract the reply text from `response.text` (or return empty string if none)
- Read token counts from `response.usage_metadata` and map them to our dict format
- Wrap the whole operation with timing to measure duration
- Catch all exceptions after retries are exhausted and raise `GeminiAPIError`
- Add logging for retry attempts

**Why:** This is the only file that needs implementation work. Everything else is already built and working.

## Tests

### Existing tests (all must pass)

**File:** `tests/test_module1.py` (locked, don't modify)

The test file has 7 tests:
1. Returns the answer text
2. Returns real token counts from metadata
3. Sends the question and instruction correctly
4. Reports call duration
5. Retries on failure and succeeds on second attempt
6. Gives up after 3 attempts
7. Live test with real Gemini (skipped unless `RUN_LIVE=1`)

**Run with:** `uv run pytest tests/test_module1.py`

### Integration verification

**Command 1:** `uv run ask.py "What is FinnacleDesk?" --as E012`
- Tests the full flow from CLI through handler to Gemini
- Must print a JSON response with reply text and usage showing token counts > 0

**Command 2:** `uv run check.py`
- Runs all system checks including calling Gemini
- All 7 checks must pass

## What We Will NOT Do

1. **Not modifying handler.py** - It already correctly calls `call_gemini()` and handles errors
2. **Not changing the retry behavior** - Exactly 3 attempts as specified, no more configuration
3. **Not adding streaming** - Simple request/response pattern only
4. **Not adding request logging** - Only retry attempts get logged (at warning level)
5. **Not creating custom exceptions** - Just use the given `GeminiAPIError`
6. **Not adding input validation** - Assume message_text and system_instruction are valid strings
7. **Not touching the @traceable decorator** - It stays exactly as written

## Implementation Order

1. **Timing wrapper** - Add code to track start time and calculate duration
2. **Retry decorator** - Add `@retry` with the specified parameters above the function body
3. **Client creation** - Create the Gemini client with the API key
4. **API call** - Call generate_content with all required parameters
5. **Response extraction** - Get text and token counts from response
6. **Error handling** - Catch all exceptions after retries and raise GeminiAPIError
7. **Logging** - Add warning log for retry attempts
8. **Return dict** - Assemble and return the result dictionary

This keeps the implementation simple and focused on the one function that needs work.
