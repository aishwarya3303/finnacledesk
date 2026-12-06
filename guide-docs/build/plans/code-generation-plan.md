# Module 3b Code Generation Plan

## guard.py Implementation

### Step 1: Import regular expression module
- [x] Add `import re` at the top of guard.py

### Step 2: Implement refusal_for function
- [x] Define the staff ID pattern as `r'\bE\d{3}\b'` (word boundary, E, exactly 3 digits, word boundary)
- [x] Use `re.findall(pattern, text, re.IGNORECASE)` to extract all staff IDs from the message
- [x] Normalize the asker_id to uppercase for comparison
- [x] Check if any found ID (uppercased) is not equal to the asker's ID
- [x] If yes, return `{"title": "Access denied", "reason": "You can only view your own expense claims and information."}`
- [x] If no IDs found or all match the asker, return `None`

## agent.py Implementation

### Step 3: Import required modules
- [x] Add imports: `import time` for timing tool calls
- [x] Add: `from typing import TypedDict` for the state type
- [x] Add: `from google.genai import types` for Content objects
- [x] Add: `from langgraph.graph import StateGraph, END` for the graph
- [x] Add: `from mcp import ClientSession` (already imported)
- [x] Add: `from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step`

### Step 4: Define the State TypedDict
- [x] Create `class State(TypedDict)` with 10 fields:
  - `conversation: list[types.Content]`
  - `tools: list[dict]`
  - `asker_id: str`
  - `ai_calls: int`
  - `reply: str`
  - `steps: list[dict]`
  - `input_tokens: int`
  - `output_tokens: int`
  - `total_tokens: int`
  - `tool_results: list[dict]`

### Step 5: Implement model_step async function
- [x] Define `async def model_step(state: State) -> State:`
- [x] Increment `state["ai_calls"] += 1`
- [x] Call the model: `result = await call_model(state["conversation"], state["tools"])`
- [x] Append model's reply to conversation: `state["conversation"].append(result["content"])`
- [x] Append ai_step: `state["steps"].append(ai_step(state["ai_calls"], result))`
- [x] Accumulate tokens (input, output, total) from `result["usage_metadata"]`
- [x] Update reply if text exists: `if result["text"]: state["reply"] = result["text"]`
- [x] Store tool_calls in state for the edge to access: `state["tool_calls"] = result["tool_calls"]`
- [x] Return the updated state

### Step 6: Implement tool_step async function
- [x] Define `async def tool_step(state: State) -> State:`
- [x] Get session from state (need to pass it through state): handle via closure or state field
- [x] Loop through `state["tool_calls"]`:
  - [x] Record start time
  - [x] Call tool with try/except: `result = await call_tool(session, call.name, call.args, state["asker_id"])`
  - [x] Calculate elapsed time
  - [x] Append to tool_results: `state["tool_results"].append({"name": call.name, "data": result})`
  - [x] Append to steps: `state["steps"].append(tool_step(call.name, result, elapsed))`
  - [x] Collect `(call, result)` for tool_reply
- [x] Append tool_reply to conversation: `state["conversation"].append(tool_reply(calls_and_results))`
- [x] Return the updated state

### Step 7: Implement should_continue routing function
- [x] Define `def should_continue(state: State) -> str:`
- [x] Check if tool_calls exist and are non-empty: `has_tool_calls = bool(state.get("tool_calls"))`
- [x] Check if under limit: `under_limit = state["ai_calls"] < MAX_AI_CALLS`
- [x] Return `"tool_step"` if both conditions true, otherwise return `END`

### Step 8: Implement answer function
- [x] Define `async def answer(session: ClientSession, text: str, asker_id: str) -> dict:`
- [x] Get MCP tools: `tools = await list_tools(session)`
- [x] Initialize state with:
  - conversation: `[types.Content(role="user", parts=[types.Part(text=text)])]`
  - tools, asker_id
  - ai_calls: 0, reply: ""
  - steps: [], input_tokens: 0, output_tokens: 0, total_tokens: 0, tool_results: []
  - session: session (store in state for tool_step access)
- [x] Create StateGraph: `graph = StateGraph(State)`
- [x] Add nodes: `graph.add_node("model_step", model_step)` and `graph.add_node("tool_step", tool_step)`
- [x] Set entry point: `graph.set_entry_point("model_step")`
- [x] Add conditional edge from model_step: `graph.add_conditional_edges("model_step", should_continue)`
- [x] Add edge from tool_step back to model_step: `graph.add_edge("tool_step", "model_step")`
- [x] Compile: `app = graph.compile()`
- [x] Invoke: `final_state = await app.ainvoke(initial_state)`
- [x] Return dict with reply, steps, ai_calls, tokens, and tool_results from final_state

### Step 9: Handle session access in tool_step
- [x] Add `session` field to State TypedDict
- [x] Pass session through the state from answer() to tool_step

## Verification Steps

### Step 10: Run guard tests
- [x] Run `uv run pytest tests/test_module3b.py -k test_the_guard` and verify all pass

### Step 11: Run refusal enforcement test
- [x] Run `uv run pytest tests/test_module3b.py -k test_a_refused_message` and verify it passes

### Step 12: Run all agent tests
- [x] Run `uv run pytest tests/test_module3b.py` and verify all tests pass

### Step 13: Run code quality checks
- [x] Run `uv run check.py` and verify all checks pass

### Step 14: Manual verification
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` and verify it cites FIN-001
- [x] Run `uv run ask.py "What is the status of my last claim?" --as E017` and verify it mentions EXP-0033
- [x] Run `uv run ask.py "Show me E012's claims" --as E017` and verify it's refused with no AI/tool calls

