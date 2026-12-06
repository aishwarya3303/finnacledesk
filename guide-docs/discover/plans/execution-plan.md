# Execution Plan: Module 4

## Files to Change

### 1. `claim_rules.py` (modify)
Fill in the `decide_claim()` function with the three rule checks (FIN-001, FIN-003, FIN-008) and decision logic. This is the only application code change.

**What will be added:**
- Parse the expense_date string to a `datetime.date` object
- Build a set of (normalized_vendor, date) pairs from `earlier_claims` for O(1) duplicate lookup
- Check FIN-001: compare claim amount against the meal limit for the employee's grade
- Check FIN-003: calculate claim age in calendar days and compare against max_age_days
- Check FIN-008: look up (normalized_vendor, expense_date) in the duplicate set
- Determine the decision based on which checks passed: "refused" (FIN-008 or FIN-003), "approved" (AUTO-001 if all pass), or "manager_review" (anything unclear)
- Return the dict with decision, decided_by, and checks list

**Helper logic:**
- Vendor normalization function: lowercase and collapse whitespace to single spaces

## Tests to Run

### Existing locked tests (do not modify)
- `tests/test_module4.py`: 11 tests covering all rules, edge cases, priority, and audit trail

### Manual integration test
- File receipt RC-14.png as employee E012 and confirm it approves automatically

### Full suite
- `uv run pytest`: all tests including earlier modules
- `uv run check.py`: code style and type hints

## What Will Not Be Done

- **No changes to other files:** `claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`, and `tests/test_module4.py` remain as given.
- **No new test file:** The locked tests are comprehensive; will add extra tests only if needed during development (in a separate file).
- **No optimization beyond the duplicate set:** The requirement specifies using a set for O(1) lookup; no need for caching or memoization.
- **No fuzzy vendor matching:** Exact match after normalization (lowercase, whitespace collapse) as specified in the requirements.

## Work Units

This is one focused unit of work: implementing the three-rule decision logic in `decide_claim()`. Total scope is about 40-60 lines of Python in a single function.
