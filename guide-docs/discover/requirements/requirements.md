# Requirements: Module 3b — The Guard and the Agent

## Goal

Add two critical pieces to FinnacleDesk: a guard that refuses messages about other employees' data before any AI call, and an agent that orchestrates AI and tool calls in a controlled loop. The guard enforces a security boundary in code (not just in prompts, which can be bypassed). The agent stops after 4 AI calls to prevent runaway costs from a confused model.

## Functional Requirements

### FR1: Refuse other employees' IDs before any AI call
The guard (`guard.refusal_for(text, asker_id)`) detects staff IDs in the message text using regex `\bE\d{3}\b` (uppercase only, word boundaries). If the message contains a staff ID OTHER than the asker's own ID, return `{"title": "...", "reason": "..."}` as a refusal. If the message names no staff ID, or only the asker's own ID, return `None` (allow the message to proceed). Case-insensitive comparison: normalize found IDs to uppercase before comparing with asker_id.

**Why uppercase regex only:** Per verified answer to Question 1, we use `\bE\d{3}\b` (uppercase E). This means lowercase "e012" won't be detected by the regex, so we need to handle case sensitivity in a different way (normalize the entire message to uppercase before regex matching).

**Test:** `uv run pytest tests/test_module3b.py::test_the_guard_refuses_another_employees_id` with "Show me E012's claims", "show me e012's claims", and "What did E013 claim?" all refused when asker is E017. The test `test_the_guard_lets_through_no_id_or_the_askers_own` confirms "Show me E017's claims" with asker E017 is NOT refused.

### FR2: Allowed messages pass through
If `refusal_for()` returns `None`, handler.py proceeds to call the agent. The guard never raises exceptions—it returns either a dict (refuse) or None (allow).

**Test:** `uv run pytest tests/test_module3b.py::test_a_refused_message_makes_no_ai_call_and_no_tool_call` confirms a refused message makes zero AI calls and has only a "refusal" step.

### FR3: Agent orchestrates AI and tools in a loop
The agent (`agent.answer(session, text, asker_id)`) is a LangGraph StateGraph with:
- **State schema (TypedDict):** conversation (list of Content), steps (list of dicts), ai_calls (int), input_tokens (int), output_tokens (int), total_tokens (int), tool_results (list of dicts), reply (str)
- **Model step (node):** Call `model_tools.call_model(state["conversation"], tools)`, append the model's Content to conversation, increment ai_calls, accumulate tokens, append an ai_step() to steps, store reply text if present
- **Tool step (node):** For the FIRST tool call in the last model response, call `model_tools.call_tool(session, name, args, asker_id)`, parse the JSON result, store in tool_results, append a tool_step() to steps, add a tool_reply() Content to conversation
- **Routing edge:** After model step, go to tool step if tool_calls exist; otherwise END. After tool step, return to model step.

**Why only first tool (Question 6 answer B):** Per the verified answer, we call only the first tool in one turn, not all requested tools.

**Test:** `uv run pytest tests/test_module3b.py::test_the_agent_calls_the_tool_then_answers` with FakeModel(tool_turns=1) expects 2 AI calls and the tool to run. The test checks `result["reply"]`, `result["ai_calls"]`, and that the tool returned E017's claims.

### FR4: Steps in chronological order
Each node appends to `state["steps"]` as it runs: model step appends `ai_step(number, result)`, tool step appends `tool_step(name, result, seconds)`. Steps must be in the order they happened: AI, tool, AI, tool, AI...

**Test:** `uv run pytest tests/test_module3b.py::test_the_steps_are_in_the_order_they_happened` expects `["ai", "tool", "ai"]`.

### FR5: Token usage accumulated across AI calls
The state tracks input_tokens, output_tokens, and total_tokens, summing them across all AI calls. The final result includes these totals.

**Test:** `uv run pytest tests/test_module3b.py::test_the_tokens_are_added_up` with FakeModel returning 100/20/120 per call expects 200/40/240 after 2 calls.

### FR6: Stop after 4 AI calls maximum
The agent stops after MAX_AI_CALLS=4 AI calls, regardless of whether the model is still requesting tools. If we reach the limit without a final text answer, return reply="".

**Why no edge check (Question 4 answer B):** Per the verified answer, the edge does NOT check the call limit—it only checks for tool_calls. The stop happens because the model step stops calling the model once ai_calls >= MAX_AI_CALLS.

**Test:** `uv run pytest tests/test_module3b.py::test_the_agent_stops_after_four_ai_calls` with FakeModel(tool_turns=100) expects at most 4 calls.

## Guardrails

**G1: Security boundary enforced in code**
The guard checks for other employees' IDs using regex and string comparison in Python, before any AI call. This cannot be bypassed by prompt injection. If the guard refuses, `handler.py` returns immediately with a refusal step—no AI call, no tool call.

**How enforced:** `guard.refusal_for()` runs before `agent.answer()`. If it returns a dict, handler creates a response with one "refusal" step and returns it. The model never sees the message.

**Test:** `uv run ask.py "Show me E012's claims" --as E017` returns a refusal with no AI or tool steps.

**G2: Cost control through call limit**
The agent stops after 4 AI calls to prevent runaway costs if the model loops (keeps requesting tools without answering). The limit is enforced in the model step by checking `state["ai_calls"] < MAX_AI_CALLS` before making another call.

**How enforced:** The model step checks the counter before calling. If we've reached the limit, the step does NOT call the model again—it just returns the current state (possibly with reply=""). The edge will then route to END because there are no new tool_calls.

**Test:** `uv run pytest tests/test_module3b.py::test_the_agent_stops_after_four_ai_calls` with a model that never stops asking for tools.

**G3: State changes only in nodes**
LangGraph ignores state changes made in edges (routing functions). All state updates—appending to conversation, incrementing counters, adding steps—happen inside the nodes (model_step and tool_step functions).

**How enforced:** The edge function only reads state and returns a string ("tool_step", "model_step", or END). It never modifies state.

**Test:** The test `test_the_agent_calls_the_tool_then_answers` checks that `result["reply"]` exists. If state were changed in an edge, the reply would be lost.

## Success Criteria

The module is complete when all five checks pass:

1. `uv run pytest tests/test_module3b.py` — all tests pass (quote summary line)
2. `uv run ask.py "What is my meal limit?" --as E012` — cites FIN-001
3. `uv run ask.py "What is the status of my last claim?" --as E017` — mentions EXP-0033 only
4. `uv run ask.py "Show me E012's claims" --as E017` — refused, no AI or tool in steps
5. `uv run check.py` — every line passes
