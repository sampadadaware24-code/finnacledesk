# Execution Plan: Module 3b

## Files to Change

### 1. `guard.py` — Implement `refusal_for()`
**What:** Fill the function that detects other employees' staff IDs and refuses those messages.

**How:**
- Import `re` for regex matching
- Use regex `\bE\d{3}\b` to find staff IDs (uppercase E + 3 digits)
- Normalize message to uppercase before regex search to catch lowercase variants
- Extract all matched IDs
- Compare each found ID (already uppercase after normalization) with asker_id
- If any ID doesn't match asker_id, return `{"title": "...", "reason": "..."}`
- Otherwise return `None`

**Why this approach:** The guard runs before any AI call, enforcing security in code. The regex with word boundaries prevents false matches like "BE012" or "E012A".

### 2. `agent.py` — Implement `answer()` with LangGraph
**What:** Build a StateGraph agent that orchestrates AI model calls and tool calls.

**How:**
- Import LangGraph: `from langgraph.graph import StateGraph, END`
- Import TypedDict: `from typing import TypedDict`
- Define state schema as TypedDict with all needed fields
- Create StateGraph instance
- Define `model_step` async function:
  - Check if ai_calls < MAX_AI_CALLS
  - If yes, call model_tools.call_model(), update conversation, counters, steps
  - If no, just return current state
- Define `tool_step` async function:
  - Get first tool call from last model response
  - Call model_tools.call_tool() with asker_id
  - Parse JSON result, store in tool_results
  - Create tool_reply Content, add to conversation
  - Append tool_step to steps
- Define routing edge function:
  - Read last model response
  - If has tool_calls, return "tool_step"
  - Otherwise return END
- Build graph: add nodes, add edges, compile
- Invoke graph with initial state
- Return final state as dict

**Why this approach:** LangGraph manages the control flow. State updates in nodes ensure they persist. The routing edge is pure—it only reads and routes.

## Tests to Run

1. **Unit tests:** `uv run pytest tests/test_module3b.py -v` — 7 tests including guard, agent, and integration
2. **Integration test 1:** `uv run ask.py "What is my meal limit?" --as E012` — Should cite FIN-001
3. **Integration test 2:** `uv run ask.py "What is the status of my last claim?" --as E017` — Should mention EXP-0033
4. **Integration test 3:** `uv run ask.py "Show me E012's claims" --as E017` — Should refuse with no AI/tool steps
5. **Style check:** `uv run check.py` — All lines must pass

## What This Plan Does NOT Include

- No changes to `mcp_runtime.py`, `model_tools.py`, `handler.py`, or `main.py`
- No changes to `tests/test_module3b.py` (locked test file)
- No conversation memory (each message is independent)
- No questions back to the user (not in this module)
- No YAML allow-list (in full build only)
- No multi-tool execution (call first tool only, per verified answer)
- No dependency changes (langgraph stays at 1.2.16)

This is one unit of work: two functions that add security (guard) and orchestration (agent) to FinnacleDesk.
