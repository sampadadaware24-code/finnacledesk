# Requirements Verification Questions - Module 1

Before writing the requirements, I need to clarify a few details about how `call_gemini()` should behave.

---

## Question 1: What should happen if the response has no text?

Sometimes a Gemini response might have an empty `text` attribute. Should we:

A. Return an empty string `""` for the reply (recommended)  
B. Raise `GeminiAPIError` because we consider this a failure  
C. Retry the call as if it failed  
D. Other (please describe)

**Recommended:** A - The docstring says to return `""` if there is no text, and handler.py can handle empty replies.

**Why:** The docstring explicitly states `"reply: the answer's text ("" if there is none)"`, so returning an empty string keeps the contract simple.

[Answer]:A

---

## Question 2: What exceptions should trigger a retry?

The tenacity retry decorator can be configured to retry on specific exceptions. Should we:

A. Retry on any exception that occurs during the call (recommended)  
B. Only retry on specific network/HTTP errors (like 503, 429)  
C. Only retry on `google.genai` specific exceptions  
D. Other (please describe)

**Recommended:** A - Retry on any exception, since the tests show `RuntimeError` being retried, and real network issues can appear as various exception types.

**Why:** The test uses a generic `RuntimeError`, suggesting we should handle any failure. This makes the function more resilient to different types of temporary issues.

[Answer]:A

---

## Question 3: How should we measure duration with retries?

When a call succeeds after one or more retries, the duration should:

A. Include all retry attempts and their wait times (recommended)  
B. Only measure the final successful call  
C. Measure only API call time, excluding wait time between retries  
D. Other (please describe)

**Recommended:** A - The total time the user waited matters for understanding real-world performance.

**Why:** From a user's perspective, the duration includes all the time spent waiting, including retries. This gives an honest picture of how long the operation took.

[Answer]:A

---

## Question 4: Should we log retry attempts?

When a call fails and we retry, should we:

A. Log each retry attempt with logger.warning (recommended)  
B. Only log the final failure if all retries are exhausted  
C. Never log retries (they're implementation details)  
D. Other (please describe)

**Recommended:** A - Logging retries helps with debugging and monitoring, without being too noisy.

**Why:** Service desk operators and developers benefit from seeing retry patterns. It helps identify when Gemini is having issues without being as severe as an error.

[Answer]:A

---

## Question 5: What message should GeminiAPIError contain?

After 3 failed attempts, the exception message should:

A. Be a short, generic message like "Gemini API failed after 3 attempts" (recommended)  
B. Include details of each failure  
C. Include the last exception's message  
D. Other (please describe)

**Recommended:** A - The task rules say "raise GeminiAPIError with a short message", and handler.py shows it in a user-facing context.

**Why:** The task explicitly asks for a short message. handler.py converts it to a friendly user message, so we don't need technical details in the exception.

[Answer]:A

---

## Assumptions

Based on the existing code and tests, I'm assuming:

1. **The API key is always available**: The code assumes `os.getenv("GEMINI_API_KEY")` returns a valid key (tests set it, production has it in .env)

2. **Response structure is consistent**: When a call succeeds, the response will always have a `usage_metadata` attribute with the three token counts we need

3. **Text extraction is straightforward**: The response has a `.text` attribute that gives us the reply string

4. **No streaming needed**: We wait for the complete response (not streaming tokens as they arrive)

5. **Thread safety not required**: The function will be called from a single request at a time (FastAPI handles concurrency at a higher level)

Please confirm these assumptions are correct, or let me know if any need adjustment.

[Assumptions confirmed? Y/N]:Y
