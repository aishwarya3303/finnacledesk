# G.U.I.D.E. Audit Trail: Module 3a

## Start, 2026-12-06T05:21:22Z
**Student said:** "<role>
Act as a careful Python engineer pairing with me. I am a student learning how AI agents use tools, so explain your choices in plain words as you go.
</role>

<context>
FinnacleDesk is a Finance help desk that runs on my laptop. Its chat page sends every message to `handle(message, asker)` in `handler.py`. Modules 1 and 2 already work: the desk answers Finance rule questions from the handbook and cites the rule ID.

In this module the desk gets its first tool for private data: an employee's own expense claims. A bank or a finance team cares about one thing above all here: an employee must never see someone else's claims, however the question is worded. That is why the tool must learn who is asking from the system, never from the AI model, which only writes the tool's arguments.

This is part 3a. Part 3b, later, builds the agent that decides when to call this tool. Until then the chat page can't use this tool, so check it with the commands in the success criteria, not in the chat page.
</context>

<given>
These files are given and already work. Read them before you plan, and use them as they are:
- `finnacle_mcp_server/server.py`: an MCP server built with FastMCP. Its `search_handbook` tool is the pattern to follow: how a tool is declared, how its description is written, and how it reads who is asking.
- `mcp_runtime.py`: opens a fresh connection to the MCP server for each message and passes who is asking in the request's `_meta`. You don't need to change it.
- `tests/test_module3a.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.
- `data/expense_claims.csv` and `data/employees.csv`: synthetic claims and staff.
</given>

<task>
Add one tool to `finnacle_mcp_server/server.py`: `get_my_expense_claims`. It returns the claims of the employee who is asking, newest first, as JSON.
</task>

<rules>
- Read the asker inside the tool with `getattr(ctx.request_context.meta, "asker_id", None)`. The meta is an object, not a dictionary. If there is no asker, raise an error that says so.
- Give the tool no inputs at all, so the model has no way to name an employee. Check that with a Pydantic model that accepts no fields.
- Write the tool's description for the AI model: what it returns, each field and its format (dates as YYYY-MM-DD, amounts in rupees), and that it takes no input.
- Log to standard error only. The MCP server talks to the desk over standard output, so a single print breaks the connection.
- Use the library versions already pinned in `pyproject.toml`: `mcp` 1.30.0. If you think a version is wrong, check PyPI rather than your memory, because these versions are newer than most training data.
</rules>

<success_criteria>
The module is done when all of these are true, each shown with real output you have just printed:
1. `uv run pytest tests/test_module3a.py` passes.
2. `uv run tools_check.py --as E017` lists EXP-0033 and no claim of any other employee.
3. `uv run tools_check.py --as E012` lists only E012's claims.
4. `uv run check.py` passes every line.
</success_criteria>

<how_we_work>
Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the tool; suggest anything more at the end in one line instead of building it.
</how_we_work>"
**Done:** Read server.py, mcp_runtime.py, tests, and data files. Created guide-state.md and audit.md.
**Decision:** Moving to Requirements stage.

## Requirements, 2026-12-06T05:26:54Z
**Student said:** "I've answered all the questions. Please continue."
**Done:** Read your answers and wrote requirements.md with goal, functional requirements, guardrails, and test mappings.
**Decision:** Waiting for your approval of the requirements.

## Requirements Approval, 2026-12-06T05:29:05Z
**Student said:** "approve and move to plan execution"
**Done:** Requirements approved.
**Decision:** Moving to Execution Plan stage.

## Execution Plan, 2026-12-06T05:30:00Z
**Student said:** "approve and move to code generation"
**Done:** Wrote execution-plan.md describing the single file change and four tests.
**Decision:** Moving to Code Generation Plan stage.

## Code Generation Plan, 2026-12-06T05:36:50Z
**Student said:** "start implementing"
**Done:** Wrote code-generation-plan.md with 7 steps, verified all 11 checklist items, confirmed logging configuration writes to stderr.
**Decision:** Starting implementation.

## Code and Test Run, 2026-12-06T05:39:59Z
**Student said:** "ready to finish"
**Done:** Implemented get_my_expense_claims tool in server.py. All tests passed: pytest (7/7), tools_check for E017 and E012, check.py (8/8).
**Decision:** Moving to Finish stage.

## Finish, 2026-12-06T05:40:12Z

### What was built
Added the `get_my_expense_claims` tool to `finnacle_mcp_server/server.py`. This tool returns an employee's expense claims as JSON, sorted by expense date (newest first). It enforces data isolation: employees can only see their own claims because the tool accepts no inputs from the AI model—identity comes exclusively from system metadata.

### Key security features
1. **Zero model inputs:** An empty Pydantic model (`GetMyExpenseClaimsInput`) ensures the AI cannot request another employee's claims
2. **System-controlled identity:** The asker is read from `ctx.request_context.meta.asker_id` (set by the desk), never from the model
3. **Mandatory authentication:** Calls without an asker_id are rejected immediately with a clear error

### Implementation details
- CSV helper function `_load_expense_claims()` reads all claims from `data/expense_claims.csv`
- Tool filters by `employee_id` matching the asker
- Sorts by `expense_date` descending
- Returns all nine CSV fields with proper formatting: dates as YYYY-MM-DD, amounts as numeric rupees
- Empty `decided_by` values preserved for pending claims
- Logging to stderr only (stdout reserved for MCP protocol)

### Verification
- **pytest:** 7/7 tests passed (tool exists, isolation, sorting, fields, no inputs, error handling, unknown employees)
- **tools_check E017:** Returns only EXP-0033 (1 claim)
- **tools_check E012:** Returns only EXP-0031 and EXP-0027 (2 claims, correctly sorted)
- **check.py:** 8/8 checks passed (all systems operational)

### What's next
Module 3b will build the agent that decides when to call this tool. The chat page doesn't use it yet.

### Files changed
- `finnacle_mcp_server/server.py`: Added imports (csv, Path), GetMyExpenseClaimsInput model, _load_expense_claims helper, and get_my_expense_claims tool (58 lines)

## Commit, 2026-12-06T05:53:18Z
**Student said:** "Please commit with the message "Module 3a: the claims tool""
**Done:** Committed 7 files (369 insertions) with message "Module 3a: the claims tool". Working tree clean.
**Decision:** Module 3a complete.

