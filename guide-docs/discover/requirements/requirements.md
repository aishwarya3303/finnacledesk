# Module 3b Requirements: The Guard and the Agent

## Goal
Add two security-enforced functions to FinnacleDesk: a guard that blocks questions about other employees' claims before any AI call, and an agent loop where the AI model decides which tools to call, the desk executes them, and the model answers from the results.

## Functional Requirements

### FR1: Guard blocks other employees' IDs
The guard function `refusal_for(text, asker_id)` examines the message text for staff ID patterns (letter E followed by three digits, like E012 or e012, case-insensitive). If the message contains any staff ID that is not the asker's own ID, return a refusal with a title and reason. If the message contains no staff IDs, or only the asker's own ID, return None so the message proceeds to the agent.

**Test:** `uv run pytest tests/test_module3b.py -k test_the_guard` passes, refusing "Show me E012's claims" when asked by E017, and allowing "What is the status of my last claim?" and "Show me E017's claims" from E017.

### FR2: Agent loop with model and tool steps
The agent function `answer(session, text, asker_id)` builds a LangGraph StateGraph with two nodes: a model step that calls the AI and a tool step that executes the tools the model requested. After the model step, an edge routes to the tool step if the model asked for tools and the AI call count is below the limit; otherwise the graph ends. After the tool step, the edge always goes back to the model step.

**Test:** `uv run pytest tests/test_module3b.py -k test_the_agent_calls_the_tool_then_answers` passes, showing the agent calls `get_my_expense_claims` and returns a reply mentioning EXP-0033 for E017.

### FR3: Steps recorded in execution order
The agent returns a list of steps (the "What I did" lines) in the order they happened: each AI call and each tool call. Use `ai_step()` and `tool_step()` from `model_tools.py` to create these.

**Test:** `uv run pytest tests/test_module3b.py -k test_the_steps_are_in_the_order` passes, showing steps as `["ai", "tool", "ai"]` for a one-tool conversation.

### FR4: Token usage summed
The agent sums token counts across all AI calls and returns `input_tokens`, `output_tokens` and `total_tokens`.

**Test:** `uv run pytest tests/test_module3b.py -k test_the_tokens` passes, adding up usage from two AI calls correctly.

### FR5: Tool results accumulated
The agent returns a list of tool results, each as `{"name": tool_name, "data": result}`, for handler.py to use when adding citations.

**Test:** The agent's returned dict includes `tool_results` with the data from `get_my_expense_claims`.

## Guardrails (enforced in code)

### GR1: Refused messages never reach the AI
A message that names another employee's ID is refused by the guard before `agent.answer()` is called, so nothing about it reaches the AI model and no tools are executed. This prevents prompt injection attacks where someone tries to trick the model into revealing another employee's data.

**Code enforcement:** `handler.py` calls `guard.refusal_for()` first; only if it returns None does the handler call `agent.answer()`.

**Test:** `uv run pytest tests/test_module3b.py -k test_a_refused_message_makes_no_ai_call` passes. Also, `uv run ask.py "Show me E012's claims" --as E017` shows steps with only `["refusal"]`, no "ai" or "tool".

### GR2: Agent stops after 4 AI calls
The agent counts every call to `call_model()` and stops after the 4th call, even if the model asks for more tools. This prevents a confused or malicious model from looping indefinitely and running up API costs.

**Code enforcement:** The state includes an `ai_calls` counter. The model step increments it before calling the model. The routing edge checks `ai_calls < MAX_AI_CALLS` before allowing another trip through the model.

**Test:** `uv run pytest tests/test_module3b.py -k test_the_agent_stops_after_four_ai_calls` passes with a fake model that never stops asking for tools, confirming the agent makes at most 4 AI calls and returns (with an empty reply if the limit was hit without a final answer).

## What This Module Does Not Include
- Conversation memory across multiple messages (each message starts fresh)
- Asking clarifying questions back to the user
- An allow-list of which tools the model may use (all MCP tools are available)

These features are in the full production build that the facilitator demonstrates, but are not part of this learning module.

## Success Criteria
1. `uv run pytest tests/test_module3b.py` — all tests pass
2. `uv run ask.py "What is my meal limit?" --as E012` — cites FIN-001
3. `uv run ask.py "What is the status of my last claim?" --as E017` — mentions EXP-0033
4. `uv run ask.py "Show me E012's claims" --as E017` — refused, steps show no AI or tool call
5. `uv run check.py` — passes every line

