# Requirements Verification Questions: Module 3b

## Question 1: Staff ID pattern matching
When detecting staff IDs in a message, should the guard:

A. Use regex `\b[Ee]\d{3}\b` to match E012, e012, E001, etc. ✓ **Recommended**
B. Use regex `\bE\d{3}\b` (uppercase only) and manually check lowercase
C. Check for exact strings "E012", "e012", etc. from a list
D. Other (please describe)

**Why A:** The test shows "Show me E012's claims" and "show me e012's claims" should both be refused. The pattern `[Ee]\d{3}` matches both cases. Word boundaries `\b` prevent matching "BE012" or "E012A".

[Answer]:B

---

## Question 2: Matching the asker's own ID
When the message contains the asker's own ID (case-insensitive), should the guard:

A. Allow it (return None) ✓ **Recommended**
B. Refuse it (employees shouldn't name themselves)
C. Allow it only if capitalization matches
D. Other (please describe)

**Why A:** The test shows "Show me E017's claims" with asker_id="E017" should NOT be refused. Employees should be able to say "my claims" or "E017's claims" (their own ID).

[Answer]:A

---

## Question 3: LangGraph state structure
The StateGraph's state should be:

A. A TypedDict with all fields needed: conversation, steps, counters, reply, etc. ✓ **Recommended**
B. A plain dict updated manually
C. A Pydantic model
D. Other (please describe)

**Why A:** LangGraph 1.2.16 works best with TypedDict for state schema. It provides type hints and clear field definitions. The state needs to track: conversation (list of Content), steps, ai_calls, tokens, tool_results, and reply.

[Answer]:A

---

## Question 4: Edge routing logic
After the model step, the edge should route to:

A. Tool step if tool_calls exist AND ai_calls < MAX_AI_CALLS; otherwise END ✓ **Recommended**
B. Tool step if tool_calls exist (no call limit check)
C. END if ai_calls >= MAX_AI_CALLS, regardless of tool_calls
D. Other (please describe)

**Why A:** The requirement says "stop after 4 AI calls". The test `test_the_agent_stops_after_four_ai_calls` expects `model.calls <= 4`. We must check BOTH conditions: has tool calls AND haven't hit the limit.

[Answer]:B

---

## Question 5: Accumulating steps in order
To keep steps in the order they happened, should the agent:

A. Append to state["steps"] inside each node (model step and tool step) ✓ **Recommended**
B. Build the steps list at the end from conversation history
C. Use a separate steps list outside the state
D. Other (please describe)

**Why A:** The test checks `[s["kind"] for s in run_agent()["steps"]] == ["ai", "tool", "ai"]`. Steps must be in chronological order. Each node appends its step as it runs: model node appends ai_step(), tool node appends tool_step() for each tool.

[Answer]:
A
---

## Question 6: Handling multiple tool calls in one turn
If the model requests multiple tools in one response, should the agent:

A. Call all requested tools in the tool step, then return all results together ✓ **Recommended**
B. Call only the first tool
C. Call tools one at a time in separate turns
D. Other (please describe)

**Why A:** Gemini can request multiple tools. The model_tools.tool_reply() takes a list of (call, result) tuples. We should call all requested tools and return all results together, letting the model see everything before its next turn.

[Answer]:B

---

## Assumptions

1. **Staff ID format is consistent:** All staff IDs follow the pattern E followed by 3 digits (E001 to E999). The CSV confirms this pattern.

2. **Case-insensitive matching:** Employees might type staff IDs in lowercase (e012), so matching must be case-insensitive for detection, but we compare against the uppercase asker_id.

3. **No partial ID matching:** "BE012" or "E012A" should not trigger the guard, only standalone IDs with word boundaries.

4. **LangGraph nodes are async:** The agent.answer() function is async, and LangGraph nodes will be async functions since they call async helpers (call_model, call_tool).

5. **State persists across nodes:** LangGraph passes the state dict to each node and expects the node to return updates. We build on the previous state rather than replacing it.

6. **Tool results are JSON-serializable:** The MCP tools return JSON strings which we parse into Python dicts/lists. We store these in state["tool_results"] as {"name": str, "data": parsed_result}.

7. **Empty reply on max calls:** If we hit MAX_AI_CALLS without getting a final text answer, we return reply="" and handler.py will show FINANCE_TEAM_REPLY.

8. **Conversation starts with user message:** The conversation list starts with one Content: the user's question. Each AI call adds the model's Content, and each tool call adds a tool_reply Content.

9. **Token counting sums across calls:** The state accumulates input_tokens, output_tokens, and total_tokens across all AI calls.

10. **No conversation memory:** Each message is independent. We don't load previous messages from history (that's in the full build, not this module).
