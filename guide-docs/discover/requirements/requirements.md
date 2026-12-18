# Requirements - Module 1: The Gemini Call

## Goal

Implement the `call_gemini()` function so FinnacleDesk can send employee questions to Google's Gemini AI and return answers with accurate token usage. This function is the bridge between our help desk and the AI model that answers questions.

## Functional Requirements

### R1: Send question to Gemini and return the answer

The function must call Google's Gemini API with the employee's question text and a system instruction that sets the AI's behavior. It returns a dictionary containing:
- The AI's reply text (or an empty string if the response has no text)
- Real token counts read from Gemini's response metadata (never estimated)
- The duration of the call in seconds

**Test:** Call the function with a test question and verify the returned dictionary has all three fields with correct types.

### R2: Retry failed calls with exponential backoff

When a call to Gemini fails (network error, rate limit, or any exception), the function automatically retries. It makes at most 3 attempts total, waiting progressively longer between attempts (1 second, 2 seconds, 4 seconds). If all 3 attempts fail, it raises `GeminiAPIError` with a short message.

**Test:** Simulate a failure using a mock client, verify the function retries and succeeds on the second attempt. Also verify that after 3 failures, `GeminiAPIError` is raised.

### R3: Track accurate token usage for cost monitoring

The function reads three token counts from Gemini's `usage_metadata`:
- `prompt_token_count` (input tokens)
- `candidates_token_count` (output tokens)  
- `total_token_count` (sum of input and output)

These numbers feed into LangSmith's cost tracking through the `@traceable` decorator, so they must be the actual values Gemini reports, never estimated or invented.

**Test:** Call the function and verify the returned token counts match the exact values in the mock response's `usage_metadata`.

### R4: Measure total call duration including retries

The duration field shows how many seconds the entire operation took, including any retry attempts and the waits between them. This gives an honest picture of user wait time.

**Test:** Verify the function returns a numeric duration value greater than or equal to zero.

## Guardrails

### G1: API key security

**What must never happen:** The Gemini API key must never appear in logs, error messages, or any file we write.

**How code enforces it:** The key is read once from `os.getenv("GEMINI_API_KEY")` and passed directly to the Gemini client. No logging statements print the key. The key stays in `.env` which is in `.gitignore`.

**Test:** Search staged files before commit using the key pattern check. No matches should be found.

### G2: Preserve tracing integration

**What must never happen:** The `@traceable` decorator line above `call_gemini()` must not be modified or removed, as it sends call data to LangSmith for cost monitoring.

**How code enforces it:** We only edit the function body, not the decorator line. Code review checks this before commit.

**Test:** Visual inspection of `gemini_client.py` confirms the `@traceable` line remains unchanged.

### G3: Don't modify locked files

**What must never happen:** The given files (`handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, `tests/test_module1.py`) must not be changed. Only `gemini_client.py` changes.

**How code enforces it:** The workflow explicitly lists which file to edit. Git diff shows only `gemini_client.py` changed.

**Test:** `git diff` shows changes only in `gemini_client.py` (and guide-docs/).
