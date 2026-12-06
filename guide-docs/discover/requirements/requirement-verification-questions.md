# Requirements Verification Questions: Module 3a

## Question 1: Date sorting order

**[Answer]: A. Sort by `expense_date` (when the expense happened).**

Claims must be sorted in descending order of `expense_date`, with the newest expense first. Do not sort by `submitted_on` or `claim_id`.

## Question 2: Error message when asker_id is missing

**[Answer]: D. Other — use `"No asker_id in request metadata"`.**

The error message must explicitly contain the word `asker`, so the missing identity is clear and can be verified by the tests.

## Question 3: Return format for dates

**[Answer]: A. Format both dates as YYYY-MM-DD.**

Both `expense_date` and `submitted_on` must be returned in `YYYY-MM-DD` format.

## Question 4: Amount field format

**[Answer]: A. Return as a number without a currency symbol (e.g., 650).**

Amounts must be numeric values representing rupees. Do not include the ₹ symbol or convert the amount into a string.

---

## Assumptions

1. **CSV file location:** Read `data/expense_claims.csv` using a path relative to the project root.
2. **Field mapping:** Return all nine CSV columns: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, and `submitted_on`.
3. **Empty decided_by:** Preserve empty values as empty strings in the JSON output.
4. **Logging level:** Use INFO-level logging, writing to standard error only. Never use `print()` in the MCP server.
5. **CSV parsing:** Use Python's standard `csv` module with `DictReader`.
6. **Unknown employee handling:** Return an empty list when the employee has no claims. Do not raise an error.
7. **Data freshness:** Read the CSV file on every tool call rather than caching its contents.
8. **Identity and security:** Obtain the employee identity exclusively through `getattr(ctx.request_context.meta, "asker_id", None)`. Never accept an employee ID or any other input from the AI model.
9. **Tool input validation:** Use a Pydantic model that accepts no fields to verify that the tool takes no model-supplied inputs.
10. **Sorting:** Sort claims by `expense_date` in descending order.
11. **Amount representation:** Return amounts as numbers without currency symbols; the tool description must specify that amounts are in rupees.