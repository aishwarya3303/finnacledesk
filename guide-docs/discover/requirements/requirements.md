# Requirements: Module 4 - Claim Decision in Code

## Goal

Implement `decide_claim()` in `claim_rules.py` to approve, refuse, or escalate an expense claim using three rules checked in plain Python code. The function is pure (no AI, files, database, or clock) so it can be tested reliably and cannot be fooled by adversarial receipt text.

## Functional Requirements

### FR-1: Check meal limit by grade (FIN-001)
The function checks if the claim amount is at or under the meal limit for the employee's grade. Grades 1, 2, and 3 have limits of ₹1,500, ₹2,000, and ₹2,500 respectively (read from the rules dict). A claim exactly at the limit passes. If the grade is empty or not found in the rule card, the claim goes to manager review (not approval).

**Test:** `test_exactly_at_the_meal_limit_passes` verifies ₹2,500 for grade 3 passes; `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval` verifies ₹2,501 goes to manager review.

### FR-2: Check the 30-day deadline (FIN-003)
The function calculates the age of the expense by subtracting the expense date from today's date, counting calendar days. A claim 30 days old passes; 31 days old is refused with `decided_by="FIN-003"`. Dates are compared as `datetime.date` objects, never as text.

**Test:** `test_thirty_days_old_passes` verifies a claim from 2026-11-09 passes on 2026-12-09 (30 days); `test_thirty_one_days_old_is_refused_by_fin_003` verifies 2026-11-08 fails (31 days).

### FR-3: Check for duplicate claims (FIN-008)
The function builds a set of (normalized_vendor, date) pairs from `earlier_claims` once at the start. For each claim, it checks if the pair already exists. Vendors are normalized by converting to lowercase and collapsing whitespace to single spaces. A duplicate is refused with `decided_by="FIN-008"`.

**Test:** `test_a_duplicate_is_refused_by_fin_008` verifies "CAFE AROMA" on 2026-12-07 matches "Cafe  Aroma " (extra spaces) on the same date.

### FR-4: Decision priority
All three checks run and are recorded. If the claim fails multiple rules, the decision follows this priority: duplicates (FIN-008) win over deadline (FIN-003), which wins over meal limit (FIN-001). A claim passing all three is approved with `decided_by="AUTO-001"`. Anything not clearly fine (over limit, unknown grade, late, duplicate) goes to manager review or refusal, never approval.

**Test:** `test_a_duplicate_wins_over_the_deadline` verifies that a claim that is both duplicate and late reports `decided_by="FIN-008"`.

### FR-5: Return detailed checks
Every decision returns a list of checks, one per rule, each with `rule_id`, `name`, `checked` (what was compared), and `passed` (boolean). This audit trail shows exactly what was evaluated.

**Test:** `test_each_check_says_what_was_compared` verifies every check has a non-empty `checked` string and a boolean `passed`.

## Guardrails

**G-1: No external dependencies.** `decide_claim()` is a pure function: no AI calls, no file reads, no database queries, no system clock. Everything it needs arrives as arguments. This makes the decision testable, predictable, and immune to prompt injection attacks hidden in receipt text.

**How enforced:** The function signature accepts only `claim`, `rules`, `earlier_claims`, and `today`. No imports of network libraries, file I/O, or AI SDKs. The locked tests run without keys or databases.

**G-2: Fail safe to manager review.** When a rule check is ambiguous (unknown grade, missing data), the claim goes to `"manager_review"`, never to `"approved"`. Only claims that clearly pass all three rules are approved.

**How enforced:** Explicit checks: if grade not in `rules["meal_limit"]`, decision is `"manager_review"`. If amount exceeds limit, decision is `"manager_review"`. Only when all checks pass does `decided_by` become `"AUTO-001"`.

**G-3: Efficient duplicate detection.** Building a set of (vendor, date) pairs once makes each duplicate check O(1), so performance doesn't degrade with many prior claims.

**How enforced:** Create the set from `earlier_claims` before the main logic. Each check is a single `in` lookup.

## How Requirements Will Be Tested

1. Run `uv run pytest tests/test_module4.py` (11 locked tests covering all three rules, edge cases, priority, and audit trail).
2. Run `uv run pytest` to confirm earlier modules' tests still pass.
3. File a real receipt with `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012`, expecting "Approved automatically (AUTO-001)".
4. Run `uv run check.py` to verify code style and type hints.
