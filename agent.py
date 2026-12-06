"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step as make_tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class State(TypedDict):
    """State for the agent graph."""
    conversation: list[types.Content]
    tools: list[dict]
    asker_id: str
    session: ClientSession
    ai_calls: int
    reply: str
    steps: list[dict]
    input_tokens: int
    output_tokens: int
    total_tokens: int
    tool_results: list[dict]
    tool_calls: list


async def model_node(state: State) -> State:
    """Call the AI model and update state with its response."""
    state["ai_calls"] += 1
    
    result = await call_model(state["conversation"], state["tools"])
    
    state["conversation"].append(result["content"])
    state["steps"].append(ai_step(state["ai_calls"], result))
    
    state["input_tokens"] += result["usage_metadata"]["input_tokens"]
    state["output_tokens"] += result["usage_metadata"]["output_tokens"]
    state["total_tokens"] += result["usage_metadata"]["total_tokens"]
    
    if result["text"]:
        state["reply"] = result["text"]
    
    state["tool_calls"] = result["tool_calls"]
    
    return state


async def tool_node(state: State) -> State:
    """Execute the tools the model requested and update state."""
    session = state["session"]
    calls_and_results = []
    
    for tool_call in state["tool_calls"]:
        start = time.time()
        try:
            result = await call_tool(session, tool_call.name, tool_call.args, state["asker_id"])
        except Exception as e:
            result = e
        elapsed = time.time() - start
        
        state["tool_results"].append({"name": tool_call.name, "data": result})
        state["steps"].append(make_tool_step(tool_call.name, result, elapsed))
        calls_and_results.append((tool_call, result))
    
    state["conversation"].append(tool_reply(calls_and_results))
    
    return state


def should_continue(state: State) -> str:
    """Route to tool_step if model asked for tools and under limit, otherwise END."""
    has_tool_calls = bool(state.get("tool_calls"))
    under_limit = state["ai_calls"] < MAX_AI_CALLS
    
    if has_tool_calls and under_limit:
        return "tool_step"
    else:
        return END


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
    tools = await list_tools(session)
    
    initial_state = State(
        conversation=[types.Content(role="user", parts=[types.Part(text=text)])],
        tools=tools,
        asker_id=asker_id,
        session=session,
        ai_calls=0,
        reply="",
        steps=[],
        input_tokens=0,
        output_tokens=0,
        total_tokens=0,
        tool_results=[],
        tool_calls=[]
    )
    
    graph = StateGraph(State)
    graph.add_node("model_step", model_node)
    graph.add_node("tool_step", tool_node)
    graph.set_entry_point("model_step")
    graph.add_conditional_edges("model_step", should_continue)
    graph.add_edge("tool_step", "model_step")
    
    app = graph.compile()
    final_state = await app.ainvoke(initial_state)
    
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"]
    }
