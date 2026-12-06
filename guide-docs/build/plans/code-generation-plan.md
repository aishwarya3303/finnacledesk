# Code Generation Plan: Module 3a

## Step 1: Create the input validation model
- [x] Add `GetMyExpenseClaimsInput` Pydantic model with no fields (empty class body or just `pass`)
- [x] This enforces that the tool accepts zero inputs from the AI model

## Step 2: Write the CSV loading helper function
- [x] Create `_load_expense_claims()` function
- [x] Use `Path(__file__).parent.parent / "data" / "expense_claims.csv"` to locate the CSV
- [x] Open with csv.DictReader to parse into dictionaries
- [x] Return list of all claim dictionaries
- [x] Handle file not found gracefully (though file exists in this project)

## Step 3: Implement the tool function signature and asker validation
- [x] Add `@mcp.tool()` decorator
- [x] Define `get_my_expense_claims(ctx: Context) -> str`
- [x] Read asker_id using `getattr(ctx.request_context.meta, "asker_id", None)`
- [x] If asker_id is None, raise ValueError with message "No asker_id in request metadata"
- [x] Log the call with `logger.info("get_my_expense_claims called by %s", asker_id)`

## Step 4: Write the docstring for the AI model
- [x] Write clear docstring explaining:
  - What the tool does (retrieves the caller's expense claims)
  - That it takes no input
  - All nine fields returned: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on
  - Date format (YYYY-MM-DD for both expense_date and submitted_on)
  - Amount format (numeric rupees, no currency symbol)
  - Sort order (newest expense first by expense_date descending)
  - Empty decided_by preserved as empty string for pending claims

## Step 5: Filter and sort claims
- [x] Load all claims using `_load_expense_claims()`
- [x] Filter to keep only claims where `claim["employee_id"] == asker_id`
- [x] Sort filtered claims by `expense_date` in descending order (newest first)

## Step 6: Format and return JSON
- [x] Convert amount field from string to int or float (numeric value only, no currency symbol)
- [x] Preserve all nine CSV columns in output: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on
- [x] Keep empty decided_by values as empty strings (csv.DictReader already does this)
- [x] Ensure both date fields are in YYYY-MM-DD format (they already are in CSV)
- [x] Return `json.dumps(claims, ensure_ascii=False)` like search_handbook does
- [x] Empty list for unknown employees is handled automatically by the filter

## Step 7: Add import statements
- [x] Add `import csv` at the top
- [x] Add `from pathlib import Path` at the top (if not already present)

## Verification after coding
- [x] Run `uv run pytest tests/test_module3a.py` and verify all 7 tests pass
- [x] Run `uv run tools_check.py --as E017` and verify only EXP-0033 appears
- [x] Run `uv run tools_check.py --as E012` and verify only E012's claims appear
- [x] Run `uv run check.py` and verify all checks pass
