"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import json
import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """The agent's state passed between nodes."""
    conversation: list[types.Content]
    steps: list[dict]
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    tool_results: list[dict]
    reply: str


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Get available tools
    tools = await list_tools(session)

    # Define the model step
    async def model_step(state: AgentState) -> AgentState:
        # Check if we've reached the call limit
        if state["ai_calls"] >= MAX_AI_CALLS:
            return state

        # Call the model
        result = await call_model(state["conversation"], tools)

        # Update state
        state["conversation"].append(result["content"])
        state["ai_calls"] += 1
        state["input_tokens"] += result["usage_metadata"]["input_tokens"]
        state["output_tokens"] += result["usage_metadata"]["output_tokens"]
        state["total_tokens"] += result["usage_metadata"]["total_tokens"]
        state["steps"].append(ai_step(state["ai_calls"], result))

        # Store reply text if present
        if result["text"]:
            state["reply"] = result["text"]

        return state

    # Define the tool step
    async def tool_step_fn(state: AgentState) -> AgentState:
        # Get the last model response
        last_content = state["conversation"][-1]
        tool_calls = [part.function_call for part in last_content.parts if part.function_call]

        if not tool_calls:
            return state

        # Call only the first tool (per verified answer to Question 6)
        tool_call = tool_calls[0]

        start = time.time()
        try:
            # Call the tool through MCP
            result_json = await call_tool(session, tool_call.name, tool_call.args or {}, asker_id)
            result_data = json.loads(result_json) if isinstance(result_json, str) else result_json
            result_or_error = result_data
        except Exception as e:
            result_or_error = e

        seconds = time.time() - start

        # Store tool result
        if not isinstance(result_or_error, Exception):
            state["tool_results"].append({"name": tool_call.name, "data": result_or_error})

        # Append tool step
        state["steps"].append(tool_step(tool_call.name, result_or_error, seconds))

        # Add tool reply to conversation
        tool_reply_content = tool_reply([(tool_call, result_or_error)])
        state["conversation"].append(tool_reply_content)

        return state

    # Define routing edge
    def route_after_model(state: AgentState) -> str:
        # Get the last content
        last_content = state["conversation"][-1]

        # Check if model requested tools
        has_tool_calls = any(part.function_call for part in last_content.parts)

        if has_tool_calls:
            return "tool_step"
        return END

    # Build the graph
    workflow = StateGraph(AgentState)

    # Add nodes
    workflow.add_node("model_step", model_step)
    workflow.add_node("tool_step", tool_step_fn)

    # Add edges
    workflow.set_entry_point("model_step")
    workflow.add_conditional_edges("model_step", route_after_model, {"tool_step": "tool_step", END: END})
    workflow.add_edge("tool_step", "model_step")

    # Compile the graph
    app = workflow.compile()

    # Initial state
    initial_state: AgentState = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "reply": ""
    }

    # Run the graph
    final_state = await app.ainvoke(initial_state)

    # Return result as dict
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"]
    }
