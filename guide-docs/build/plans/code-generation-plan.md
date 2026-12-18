# Code Generation Plan - Module 1: The Gemini Call

## Implementation Steps for `call_gemini()` in `gemini_client.py`

### Step 1: Create inner function with retry decorator
- [x] Define an inner function `_make_call()` that will contain the actual API call logic
- [x] Add tenacity's `@retry` decorator with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`
- [x] Add `before_sleep` callback to log retry attempts using `logger.warning()`

**Why inner function:** Tenacity's retry decorator needs to wrap the part that might fail (the API call), but we need to measure the total time including retries. An inner function lets us time the whole operation while retrying just the API call portion.

### Step 2: Implement the API call in inner function
- [x] Create Gemini client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Build config: `config = types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Call API: `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=config)`
- [x] Return the response object

**Why this order:** Client creation first, then config, then the call itself. This matches the pattern specified in the task rules.

### Step 3: Extract response data
- [x] Get reply text: `reply = response.text if hasattr(response, 'text') and response.text else ""`
- [x] Read usage metadata and extract three token counts:
  - `input_tokens = response.usage_metadata.prompt_token_count`
  - `output_tokens = response.usage_metadata.candidates_token_count`
  - `total_tokens = response.usage_metadata.total_token_count`

**Why hasattr check:** Protects against responses that might not have a text attribute, returning empty string as specified in requirements.

### Step 4: Add timing measurement
- [x] Record start time: `start_time = time.time()`
- [x] Wrap the inner function call in try/except
- [x] Calculate duration after call completes: `duration = time.time() - start_time`

**Why time.time():** Standard Python timing that measures wall clock time including all retry waits.

### Step 5: Add error handling
- [x] Catch all exceptions after `_make_call()` exhausts its retries
- [x] Raise `GeminiAPIError("Gemini API failed after 3 attempts")`

**Why catch all:** Any exception from the API call (network, auth, rate limit) should become a GeminiAPIError after retries are exhausted.

### Step 6: Return result dictionary
- [x] Build and return dict with three keys:
  - `"reply"`: the extracted reply text
  - `"usage_metadata"`: dict with `input_tokens`, `output_tokens`, `total_tokens`
  - `"duration"`: the calculated duration in seconds

**Why this structure:** Matches what handler.py expects and what the tests verify.

### Step 7: Verify against tests
- [x] Run `uv run pytest tests/test_module1.py` and confirm all tests pass
- [x] Check the terminal output shows "passed" for all non-live tests

## Expected Code Structure

```python
@traceable(...)  # Given, don't change
def call_gemini(message_text: str, system_instruction: str) -> dict:
    """..."""  # Given docstring, don't change
    
    # Step 4: Start timing
    start_time = time.time()
    
    # Step 1: Inner function with retry
    @retry(stop=stop_after_attempt(3), 
           wait=wait_exponential(multiplier=1, min=1, max=4),
           before_sleep=log_retry)
    def _make_call():
        # Step 2: API call
        client = genai.Client(...)
        config = types.GenerateContentConfig(...)
        return client.models.generate_content(...)
    
    # Step 4 & 5: Call with error handling
    try:
        response = _make_call()
    except Exception:
        raise GeminiAPIError(...)
    
    # Step 3: Extract data
    reply = ...
    tokens = {...}
    
    # Step 4: Calculate duration
    duration = time.time() - start_time
    
    # Step 6: Return
    return {"reply": reply, "usage_metadata": tokens, "duration": duration}
```

## Checklist Before Proceeding

- [ ] The retry uses `stop_after_attempt(3)` (exactly 3 attempts)
- [ ] The retry uses `wait_exponential(multiplier=1, min=1, max=4)` for backoff
- [ ] The `@traceable` line stays unchanged
- [ ] Token counts are read from response, never hardcoded
- [ ] API key comes from `os.getenv("GEMINI_API_KEY")`
