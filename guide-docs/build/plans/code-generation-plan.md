# Code Generation Plan: Module 4

## File: `claim_rules.py`

Replace the `raise NotImplementedError` in `decide_claim()` with the following implementation:

### Step 1: Parse the expense date
- [x] Convert `claim["expense_date"]` from string "YYYY-MM-DD" to `datetime.date` object using `datetime.fromisoformat()`

### Step 2: Build the duplicate detection set
- [x] Create a helper function `_normalize_vendor(vendor: str) -> str` that converts to lowercase and collapses whitespace to single spaces using `" ".join(vendor.lower().split())`
- [x] Build a set of (normalized_vendor, expense_date) tuples by iterating through `earlier_claims`
- [x] For each earlier claim, normalize its vendor and add the tuple to the set

### Step 3: Check FIN-001 (meal limit by grade)
- [x] Look up the grade in `rules["meal_limit"]` to get the limit for this employee
- [x] If grade not found (empty string or missing key), set `meal_check_passed = False` with appropriate "checked" message
- [x] Otherwise compare `claim["amount"] <= limit` and record the result
- [x] Create the FIN-001 check dict with rule_id, name, checked (showing amount vs limit and grade), and passed

### Step 4: Check FIN-003 (30-day deadline)
- [x] Calculate the claim age: `age_days = (today - expense_date).days`
- [x] Compare `age_days <= rules["max_age_days"]`
- [x] Create the FIN-003 check dict with rule_id, name, checked (showing age vs max_age_days), and passed

### Step 5: Check FIN-008 (duplicate)
- [x] Normalize the claim's vendor using the helper function
- [x] Check if `(normalized_vendor, claim["expense_date"])` exists in the duplicate set
- [x] A match means `passed = False` (it's a duplicate)
- [x] Create the FIN-008 check dict with rule_id, name, checked (showing what was compared), and passed

### Step 6: Determine the decision and decided_by
- [x] If FIN-008 failed (duplicate): decision = "refused", decided_by = "FIN-008"
- [x] Else if FIN-003 failed (late): decision = "refused", decided_by = "FIN-003"
- [x] Else if FIN-001 failed (over limit or unknown grade): decision = "manager_review", decided_by = ""
- [x] Else all checks passed: decision = "approved", decided_by = "AUTO-001"

### Step 7: Return the result
- [x] Return dict with keys: decision, decided_by, checks (list of three check dicts in order: FIN-001, FIN-003, FIN-008)

## Verification

After implementation:
- [ ] Run `uv run pytest tests/test_module4.py` - all 11 tests must pass
- [ ] Run `uv run pytest` - all tests including earlier modules must pass
- [ ] Run `uv run check.py` - all checks must pass
- [ ] Manual test: `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` - must show "Approved automatically (AUTO-001)"
