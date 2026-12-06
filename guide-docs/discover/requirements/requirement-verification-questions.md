# Module 3b: Requirement Verification Questions

## Question 1: Staff ID pattern matching
When checking if a message names another employee's ID, should the guard match:
- **A. Only exact patterns** like `E012` or `e012` (letter E followed by exactly 3 digits)
- **B. Any employee ID pattern** including variations like `E12` (fewer digits) or `E0012` (more digits)
- **C. Also match without the hyphen** like `E 012` or written forms like "employee 012"
- **D. Other (please describe)**

**Recommended: A** — The tests use E012 and e012, and the existing code in `handler.py` loads from `employees.csv` where IDs follow the E### pattern. Matching only the exact pattern prevents false positives.

[Answer]: A — Match only E followed by exactly three digits, case-insensitively, such as E012 or e012.

## Question 2: Multiple staff IDs in one message
If a message mentions multiple staff IDs, like "Compare E012's claims with E017's claims":
- **A. Refuse if ANY of the IDs is not the asker's own**
- **B. Allow if the asker's ID is included**, even if other IDs are also mentioned
- **C. Only refuse if NONE of the IDs match the asker's**
- **D. Other (please describe)**

**Recommended: A** — The guardrail is "a question about another employee's claims is refused", so any mention of someone else's ID should be blocked.

[Answer]: A — Refuse if any mentioned employee ID does not belong to the asker, even if their own ID is also included.

## Question 3: Agent loop termination condition
The agent should stop after 4 AI calls. When exactly does this limit apply?
- **A. Count every call to call_model()**, stop after the 4th call even if it asks for more tools
- **B. Allow the 4th call to request tools and run them**, but don't make a 5th call
- **C. Count only calls that request tools**, so the final answering call doesn't count toward the limit
- **D. Other (please describe)**

**Recommended: A** — The test `test_the_agent_stops_after_four_ai_calls` checks `model.calls <= agent.MAX_AI_CALLS == 4`, meaning we count every AI call and stop at 4 regardless of whether the model finished its answer.

[Answer]: A — Count every call to `call_model()`. Stop after the fourth call, even if it requests another tool.

## Question 4: What happens when the limit is reached?
If the agent hits the 4-call limit without getting a final text answer:
- **A. Return empty string** for the reply (as the code comment suggests)
- **B. Return an error message** like "I couldn't complete this request"
- **C. Return the last tool results** as text
- **D. Other (please describe)**

**Recommended: A** — The docstring says the reply is `""` if stopped at the limit, and `handler.py` will substitute `FINANCE_TEAM_REPLY` for empty replies.

[Answer]: A — Return an empty string if the limit is reached without a final answer. The handler will substitute the Finance team message.

## Question 5: LangGraph routing decision
The edge after the model step should route to:
- **A. Tool step if model asked for tools AND ai_calls < MAX_AI_CALLS**, otherwise END
- **B. Tool step if model asked for tools**, then check the limit after tools run
- **C. Always tool step if tools requested**, let the model step itself check the limit
- **D. Other (please describe)**

**Recommended: A** — This ensures we never make more than 4 AI calls total. The routing edge checks both conditions before going to tools.

[Answer]: A — Route to the tool step only when tools are requested and `ai_calls` is less than `MAX_AI_CALLS`. Otherwise, end the graph.

## Question 6: State structure for the StateGraph
What fields should the state TypedDict include?
- **A. Only the minimum needed**: conversation (list of Content), tools (list), asker_id, ai_calls, and reply
- **B. Also track tokens and tool_results** in the state so nodes can update them
- **C. Keep everything in the state** including steps list, all token counts, etc.
- **D. Other (please describe)**

**Recommended: B** — The agent needs to return reply, steps, ai_calls, tokens (input/output/total) and tool_results. All of these should be in state so both nodes can update them as the conversation proceeds.

[Answer]: B — Include conversation, tools, asker_id, ai_calls, reply, token counts and tool_results in the state. Also maintain the steps list so execution history is preserved.

---

## Assumptions
1. The staff ID pattern is exactly one letter 'E' followed by three digits (E012), case-insensitive
2. The guard should check the entire message text for any occurrence of a staff ID pattern
3. The agent will use LangGraph's StateGraph with two nodes (model_step and tool_step) and conditional routing
4. Each step appends to the steps list rather than replacing it, so they stay in order
5. The session parameter gives us access to MCP tools through the given helper functions
6. Tool results should be accumulated in a list throughout the conversation for the return value