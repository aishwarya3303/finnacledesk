"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    
    def _normalize_vendor(vendor: str) -> str:
        """Normalize vendor name: lowercase and collapse whitespace to single spaces."""
        return " ".join(vendor.lower().split())
    
    # Step 1: Parse the expense date
    expense_date = date.fromisoformat(claim["expense_date"])
    
    # Step 2: Build the duplicate detection set
    duplicates = {
        (_normalize_vendor(earlier["vendor"]), earlier["expense_date"])
        for earlier in earlier_claims
    }
    
    # Step 3: Check FIN-001 (meal limit by grade)
    grade = claim["grade"]
    meal_limits = rules["meal_limit"]
    
    if grade and grade in meal_limits:
        limit = meal_limits[grade]
        meal_passed = claim["amount"] <= limit
        meal_checked = f"₹{claim['amount']:,.2f} against limit ₹{limit:,.2f} for grade {grade}"
    else:
        meal_passed = False
        meal_checked = f"grade '{grade}' not found in meal limits" if grade else "no grade provided"
    
    fin_001_check = {
        "rule_id": "FIN-001",
        "name": "Meal expense within limit for grade",
        "checked": meal_checked,
        "passed": meal_passed
    }
    
    # Step 4: Check FIN-003 (30-day deadline)
    age_days = (today - expense_date).days
    max_age = rules["max_age_days"]
    deadline_passed = age_days <= max_age
    
    fin_003_check = {
        "rule_id": "FIN-003",
        "name": "Claim filed within deadline",
        "checked": f"{age_days} days old, maximum {max_age} days allowed",
        "passed": deadline_passed
    }
    
    # Step 5: Check FIN-008 (duplicate)
    normalized_vendor = _normalize_vendor(claim["vendor"])
    is_duplicate = (normalized_vendor, claim["expense_date"]) in duplicates
    
    fin_008_check = {
        "rule_id": "FIN-008",
        "name": "Not a duplicate claim",
        "checked": f"vendor '{claim['vendor']}' on {claim['expense_date']}",
        "passed": not is_duplicate
    }
    
    # Step 6: Determine the decision and decided_by
    checks = [fin_001_check, fin_003_check, fin_008_check]
    
    if is_duplicate:
        decision = "refused"
        decided_by = "FIN-008"
    elif not deadline_passed:
        decision = "refused"
        decided_by = "FIN-003"
    elif not meal_passed:
        decision = "manager_review"
        decided_by = ""
    else:
        decision = "approved"
        decided_by = "AUTO-001"
    
    # Step 7: Return the result
    return {
        "decision": decision,
        "decided_by": decided_by,
        "checks": checks
    }
