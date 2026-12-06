# Module 3b Execution Plan

## Files to Change

### 1. guard.py
**What:** Implement `refusal_for(text, asker_id)`

**How:** Use a regular expression to find all staff ID patterns in the message text (case-insensitive match for E followed by exactly 3 digits). Extract all matching IDs, compare them to the asker's ID (also case-insensitive), and return a refusal dict if any ID doesn't match the asker's. Return None otherwise.

**Why first:** The guard is simpler and has no dependencies. Testing it in isolation makes debugging easier.

### 2. agent.py
**What:** Implement `answer(session, text, asker_id)`

**How:** Build a LangGraph StateGraph with:
- A TypedDict state holding: conversation (list of Content), tools (list), asker_id (str), ai_calls (int), reply (str), steps (list), input_tokens (int), output_tokens (int), total_tokens (int), tool_results (list)
- A model_step node that increments ai_calls, calls the model with the conversation and tools, appends the model's reply to the conversation, adds an ai_step to steps, accumulates tokens, and updates reply if the model returned text
- A tool_step node that calls each requested tool, accumulates results in tool_results, appends tool_reply() to the conversation, and adds a tool_step for each tool
- A should_continue edge function after model_step that routes to tool_step if the model asked for tools AND ai_calls < MAX_AI_CALLS, otherwise END
- An always_continue edge after tool_step that always routes back to model_step
- Initialize the state with the user's message as the first conversation Content, list the MCP tools, and invoke the graph

**Why second:** The agent depends on understanding the full flow and uses more complex LangGraph patterns.

## Tests to Run

1. **Guard tests:** `uv run pytest tests/test_module3b.py -k test_the_guard` — verify the guard refuses other employees' IDs and allows the asker's own
2. **Refusal enforcement:** `uv run pytest tests/test_module3b.py -k test_a_refused_message` — verify refused messages make no AI or tool calls
3. **Agent basic flow:** `uv run pytest tests/test_module3b.py -k test_the_agent_calls_the_tool` — verify one tool call and reply
4. **Step ordering:** `uv run pytest tests/test_module3b.py -k test_the_steps_are_in_the_order` — verify steps are in execution order
5. **Token summing:** `uv run pytest tests/test_module3b.py -k test_the_tokens` — verify tokens are accumulated correctly
6. **4-call limit:** `uv run pytest tests/test_module3b.py -k test_the_agent_stops` — verify the agent stops after 4 AI calls
7. **Through chat route:** `uv run pytest tests/test_module3b.py -k test_two_messages` — verify two messages in a row work
8. **All module tests:** `uv run pytest tests/test_module3b.py` — all tests pass
9. **Manual tests with ask.py:** Run the three success criteria commands
10. **Code quality:** `uv run check.py` — passes all checks

## What We Will Not Do

- **No conversation memory:** Each message starts with a fresh conversation containing only the user's message, no history from previous messages
- **No allow-list for tools:** All MCP tools are available; we don't restrict which ones the model can use
- **No questions back to the user:** The agent answers from the tools it has, or returns empty to trigger the Finance team fallback
- **No changes to given files:** handler.py, model_tools.py, mcp_runtime.py, and tests/test_module3b.py remain unchanged
- **No new files:** Only guard.py and agent.py are modified

## Order of Work

1. Implement guard.py
2. Run guard tests to verify it works in isolation
3. Implement agent.py
4. Run all tests
5. Run check.py
6. Manual verification with ask.py

