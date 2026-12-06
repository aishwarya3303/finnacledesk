# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1. **Architecture:** Module 3b extends the existing FastAPI application by adding a privacy guard and a LangGraph-based agent. The handler checks the user's request through `guard.py` before passing an allowed request to `agent.py`. The agent coordinates model calls and MCP tool execution.

2. **Answer correctness:** The guard checks employee IDs mentioned in the user's message. It allows requests containing no employee ID or only the asker's own ID, and refuses requests mentioning another employee's ID. The agent is designed to retrieve handbook rules or expense claims through the available MCP tools and use their results to generate an answer.

3. **Privacy and access control:** I worked on the guard logic in `guard.py`. It uses a case-insensitive regular expression to detect employee IDs in the format `E` followed by three digits. If any detected ID differs from the authenticated asker's ID, the request is refused before any AI or tool call.

4. **Model API failure and call limits:** Module 3b uses the existing `call_model()` helper, so Gemini integration and its retry handling remain unchanged. I designed the agent with a maximum of four AI calls per request. If the limit is reached without a final answer, the reply remains empty so the handler can use `FINANCE_TEAM_REPLY`.

5. **Data sent to the model:** The agent passes the conversation and available tool definitions to `call_model()`. The authenticated `asker_id` is maintained in the agent state and passed to tool execution. This ensures that employee identity is not taken from an ID supplied by the model.

6. **Data structures and algorithms:** Module 3b uses LangGraph's `StateGraph` with two main nodes: `model_step` and `tool_step`. The state tracks the conversation, available tools, asker ID, AI call count, reply, execution steps, token usage and tool results. Conditional routing sends the workflow to a tool when requested and when the call limit permits; otherwise, it ends the workflow.

7. **Cost and latency:** The agent tracks input, output and total tokens across model calls by accumulating usage metadata. Tool execution results and execution steps are also recorded. The monetary cost and actual Module 3b latency have not yet been verified.

8. **What I built:** Module 3b is designed around two main components: `guard.py`, which prevents requests involving other employees' information, and `agent.py`, which coordinates model and MCP tool calls through LangGraph. The implementation is intended to enforce the four-call limit, maintain token usage and collect tool results for the handler. Implementation and test results still need to be verified before claiming the module is complete.