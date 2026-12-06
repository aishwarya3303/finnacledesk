# Requirements: Module 3a — Expense Claims Tool

## Goal
Add a secure tool to the MCP server that lets an employee see their own expense claims through the AI desk, ensuring no employee can ever see another employee's claims.

## Functional Requirements

### FR1: Return the asker's claims only
The tool returns a JSON list of expense claims belonging to the employee who is asking. Each claim includes these fields:
- `claim_id` (e.g., "EXP-0033")
- `employee_id` (e.g., "E017")
- `expense_date` (format: YYYY-MM-DD)
- `vendor` (e.g., "The Bay Leaf")
- `category` (e.g., "client_entertainment")
- `amount` (numeric rupees, e.g., 4200)
- `status` (e.g., "pending", "approved")
- `decided_by` (empty string when pending)
- `submitted_on` (format: YYYY-MM-DD)

Claims are sorted by `expense_date` in descending order (newest expense first). An employee with no claims receives an empty list, not an error.

**Test:** `test_an_employee_sees_only_their_own_claims` and `test_claims_come_newest_first` verify this.

### FR2: Accept no model-supplied inputs
The tool takes zero inputs from the AI model, so the model has no way to request another employee's claims. A Pydantic model with no fields enforces this constraint.

**Test:** `test_the_tool_takes_no_inputs` checks the tool's input schema is empty.

### FR3: Read the asker from request metadata
The tool reads who is asking from `ctx.request_context.meta.asker_id` using `getattr(ctx.request_context.meta, "asker_id", None)`. The desk (via `mcp_runtime.py`) puts the employee ID there; the AI model never sees it and cannot influence it.

**Test:** `test_an_employee_sees_only_their_own_claims` verifies the tool respects the asker_id passed in metadata.

### FR4: Refuse calls without an asker
When `asker_id` is missing from the request metadata, the tool raises a clear error containing the word "asker".

**Test:** `test_a_call_with_no_asker_is_refused` verifies the error message.

## Guardrails

**Guardrail 1: Cross-employee data leakage is impossible**
- Enforcement: The tool accepts no inputs from the model, only from system metadata. The filtering logic uses only `asker_id` from metadata.
- Test: `test_the_tool_takes_no_inputs` confirms zero model inputs; `test_an_employee_sees_only_their_own_claims` confirms filtering works.

**Guardrail 2: Output isolation prevents server crashes**
- Enforcement: All logging uses `logger.info()` to stderr. No code uses `print()` or writes to stdout, which would break the MCP protocol.
- Test: Manual inspection of code during review; successful MCP communication in all tests proves stdout is clean.

**Guardrail 3: Identity is mandatory**
- Enforcement: If `asker_id` is None, the tool raises an error immediately, before reading any data.
- Test: `test_a_call_with_no_asker_is_refused` verifies this.

## Data Source
The tool reads `data/expense_claims.csv` on every call (no caching), using Python's csv.DictReader.

## Non-Functional Requirements
- Use mcp library version 1.30.0 as pinned in pyproject.toml
- Follow the pattern of `search_handbook` for tool declaration, context usage, and logging
- Write a clear tool description for the AI model explaining what it returns and that it takes no input
