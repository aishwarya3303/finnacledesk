# Execution Plan: Module 3a

## Files to Add or Change

### 1. `finnacle_mcp_server/server.py`
**Change:** Add the `get_my_expense_claims` tool after the existing `search_handbook` tool.

**What will be added:**
- A Pydantic model `GetMyExpenseClaimsInput` that accepts no fields (empty model)
- A helper function `_load_expense_claims()` that reads and parses `data/expense_claims.csv`
- The `@mcp.tool()` decorated function `get_my_expense_claims(ctx: Context)` that:
  - Reads the asker_id from `ctx.request_context.meta` using `getattr()`
  - Raises an error if asker_id is None
  - Loads all claims from CSV
  - Filters claims by asker's employee_id
  - Sorts by expense_date descending (newest first)
  - Formats dates as YYYY-MM-DD
  - Converts amounts to numeric values
  - Returns JSON
  - Logs the call to stderr at INFO level

**Pattern followed:** Mirrors `search_handbook` structure with Context parameter, logging, and JSON return.

## Tests to Run

1. **`uv run pytest tests/test_module3a.py`** — Runs all 7 locked tests:
   - Tool exists in MCP server
   - Employee sees only their own claims
   - Claims sorted newest first
   - Each claim has the correct fields
   - Tool accepts no inputs
   - Calls without asker are refused
   - Unknown employees get empty list

2. **`uv run tools_check.py --as E017`** — Verifies E017 sees only EXP-0033

3. **`uv run tools_check.py --as E012`** — Verifies E012 sees only their two claims (EXP-0031, EXP-0027)

4. **`uv run check.py`** — Runs the project's full validation suite

## What Will Not Be Done

- No changes to `mcp_runtime.py`, `handler.py`, or any files outside `finnacle_mcp_server/`
- No changes to the locked test file `tests/test_module3a.py`
- No agent logic (that's Module 3b)
- No caching of CSV data (read on every call for simplicity)
- No integration with the chat page yet (Module 3b handles that)
- No additional fields beyond what's in the CSV
- No filtering by status, date range, or amount (return all claims for the asker)
