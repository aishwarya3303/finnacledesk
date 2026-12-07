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

## Your notes


1. **Architecture:** The project uses an existing FastAPI application, with `handle()` coordinating incoming requests. Module 3b adds a privacy guard in `guard.py` and a LangGraph-based agent in `agent.py`, while Module 4 adds deterministic claim-decision logic in `claim_rules.py`. Module 5 adds manager approval through `approvals.py`, `approval_pages.py` and four security functions in `links.py`, keeping human approval separate from automated claim decisions.

2. **Answer correctness:** Module 2 uses vector similarity and top-k retrieval to find relevant handbook rules, then checks that returned rule IDs belong to the retrieved results. Module 4 checks claims against three rules: `FIN-001`, `FIN-003` and `FIN-008`. In Module 6, I added two eval scenarios in `evals/scenarios.yaml` to check normal receipt approval and hidden-instruction handling.

3. **Privacy and access control:** In Module 3b, `guard.py` uses a case-insensitive regular expression to detect employee IDs in the `E` followed by three digits format. If a request contains another employee's ID, it is refused before any AI or tool call. In Module 4, claims exceeding the meal limit or having an unknown grade limit are sent for `manager_review` instead of being automatically approved. Module 5 adds manager-controlled approval and rejection using signed links, ensuring that modified links are refused and only the first decision is recorded.

4. **Model API failure and call limits:** Module 1's `call_model()` helper retries failed model requests using exponential backoff, with a growing wait between attempts, before returning an apology if the API continues to fail. Module 3b limits the agent to four AI calls per request. Module 4's `decide_claim()` is deterministic and does not require an AI call.

5. **Data sent to the model:** Module 1 uses made-up project data and stores API keys in `.env`. In Module 3b, the authenticated `asker_id` is maintained in the agent state and passed to tool execution, rather than trusting an employee ID supplied by the model. Module 4 evaluates claim data in code instead of sending the decision to an AI model. Module 5 uses HMAC-SHA256 signatures to protect manager decision links; the signing key is stored in `data/approval.key` and is not exposed in logs or committed to Git.

6. **Data structures and algorithms:** Module 3b uses LangGraph's `StateGraph`, with `model_step` and `tool_step` nodes and conditional routing. Module 4 uses a set of `(vendor, date)` pairs built from earlier claims to check duplicates efficiently. Vendor names are normalized before comparison, and dates are compared using `datetime.date` rather than strings. Module 5 uses HMAC-SHA256 to sign approval links and a single conditional SQL `UPDATE` with `WHERE claim_id = ? AND status = 'manager_review'` to implement first-click-wins. `hmac.compare_digest()` verifies signatures safely.

7. **Cost and latency:** The agent tracks input, output and total token usage across model calls. Module 6's eval report measures task success, hallucination rate, cost and latency. Replay mode uses recorded Gemini responses, so CI makes no new API calls. The eval suite is expected to pass all 14 cases.

8. **What I built:** In Module 3b, I worked on the privacy guard in `guard.py` and the LangGraph agent in `agent.py`. In Module 4, I implemented `decide_claim()` in `claim_rules.py`, covering the meal limit (`FIN-001`), the 30-day deadline (`FIN-003`) and duplicate detection (`FIN-008`), with duplicate refusal taking priority over late-claim refusal. The Module 4 test file passed all 11 tests, although the full test suite still has 12 unresolved failures. In Module 5, I implemented four functions in `links.py`: `sign()`, `make_token()`, `check_token()` and `record_decision()`. In Module 6, I added two eval scenarios in `evals/scenarios.yaml` and used replay mode to test them with recorded Gemini responses. GitHub Actions runs the tests and evals on every push.