# Requirement Verification Questions: Module 4

## Question 1: Date comparison for the deadline check
When checking if a claim is within 30 days, should we:

A. Count calendar days (the date 30 days ago passes, 31 days ago fails) ✓ **Recommended**  
B. Count business days only (excluding weekends and holidays)  
C. Use a strict "less than 30 days" rule (30 days ago fails)  
D. Other (please describe)

**Why A:** The test shows `expense_date="2026-11-09"` passes when today is `2026-12-09` (exactly 30 days), and `2026-11-08` fails (31 days). The rule card says "30 calendar_days", and counting calendar days is simpler and matches the locked test.

[Answer]: A

---

## Question 2: Vendor normalization for duplicate detection
When comparing vendor names, should we:

A. Normalize to lowercase and collapse all whitespace to single spaces ✓ **Recommended**  
B. Also remove punctuation (e.g., "Cafe-Aroma" matches "Cafe Aroma")  
C. Use fuzzy matching (e.g., allow small typos)  
D. Other (please describe)

**Why A:** The test shows `"CAFE AROMA"` matches `"Cafe  Aroma "` (different case, extra spaces). The requirement says "ignoring capitals and extra spaces" but doesn't mention punctuation or fuzzy matching. Keeping it simple avoids false positives.

[Answer]: A

---

## Question 3: Order of rule checks
The docstring says "The three rules, in this order" and lists FIN-001, FIN-003, FIN-008. Should we:

A. Check all three rules always, but report the first failure in priority order: FIN-008 (duplicate) wins over FIN-003 (deadline) ✓ **Recommended**  
B. Stop checking as soon as one rule fails  
C. Check in the listed order and stop at the first failure  
D. Other (please describe)

**Why A:** The test `test_a_duplicate_wins_over_the_deadline` shows that when a claim is both a duplicate and late, `decided_by` is "FIN-008". This means we check all rules but duplicates take priority in the decision. All checks are recorded regardless.

[Answer]: A

---

## Assumptions

Based on the docstring, locked tests, and given files, I'm assuming:

1. **Date format:** The `expense_date` arrives as a string "YYYY-MM-DD" in the claim dict, which I'll parse to `datetime.date` for comparison.

2. **Empty grade handling:** A grade of `""` (empty string) means no known limit, so the claim goes to manager review (the test `test_no_known_limit_for_the_grade_goes_to_the_manager` confirms this).

3. **Exact amount check:** "At or under" means `<=`, so a claim exactly at the limit (e.g., ₹2,500 for grade 3) passes.

4. **Earlier claims format:** Each item in `earlier_claims` has at least `vendor` and `expense_date` keys, both strings.

5. **Return shape:** The result always has `decision`, `decided_by`, and `checks` (a list of dicts with `rule_id`, `name`, `checked`, `passed`).

Please confirm if these assumptions are correct, or let me know if anything needs adjustment.
