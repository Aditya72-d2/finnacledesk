"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


def _normalize_vendor(vendor: str) -> str:
    """Normalize vendor name: strip whitespace, lowercase, collapse multiple spaces."""
    return " ".join(vendor.strip().lower().split())


def _format_rupees(amount: float) -> str:
    """Format amount as whole rupees with comma separators."""
    return f"₹{amount:,.0f}"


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
    # Step 3: Build duplicate-detection set
    earlier_set = set()
    for ec in earlier_claims:
        normalized = _normalize_vendor(ec["vendor"])
        earlier_set.add((normalized, ec["expense_date"]))
    
    # Step 4: Evaluate FIN-001 (meal limit)
    grade = claim["grade"]
    amount = claim["amount"]
    meal_limits = rules["meal_limit"]
    
    limit = meal_limits.get(grade)
    if limit is None:
        check_fin001_passed = False
        check_fin001_description = f"grade {grade or '(empty)'}, no limit found"
    else:
        check_fin001_passed = amount <= limit
        check_fin001_description = f"{_format_rupees(amount)} against the grade {grade} limit of {_format_rupees(limit)}"
    
    check_fin001 = {
        "rule_id": "FIN-001",
        "name": "Meal limit for grade",
        "checked": check_fin001_description,
        "passed": check_fin001_passed
    }
    
    # Step 5: Evaluate FIN-003 (deadline)
    expense_date = date.fromisoformat(claim["expense_date"])
    age_days = (today - expense_date).days
    
    check_fin003_passed = 0 <= age_days <= 30
    check_fin003_description = f"{age_days} days old (expense date {claim['expense_date']}, today {today})"
    
    check_fin003 = {
        "rule_id": "FIN-003",
        "name": "Within 30 days",
        "checked": check_fin003_description,
        "passed": check_fin003_passed
    }
    
    # Step 6: Evaluate FIN-008 (duplicate)
    normalized_vendor = _normalize_vendor(claim["vendor"])
    is_duplicate = (normalized_vendor, claim["expense_date"]) in earlier_set
    
    check_fin008_passed = not is_duplicate
    check_fin008_description = f"vendor '{claim['vendor']}' on {claim['expense_date']}"
    
    check_fin008 = {
        "rule_id": "FIN-008",
        "name": "Not a duplicate",
        "checked": check_fin008_description,
        "passed": check_fin008_passed
    }
    
    # Step 7: Collect checks
    checks = [check_fin001, check_fin003, check_fin008]
    
    # Step 8: Determine decision by priority
    if not check_fin008["passed"]:
        decision = "refused"
        decided_by = "FIN-008"
    elif not check_fin003["passed"] and age_days > 30:
        decision = "refused"
        decided_by = "FIN-003"
    elif not check_fin003["passed"] and age_days < 0:
        decision = "manager_review"
        decided_by = ""
    elif not check_fin001["passed"]:
        decision = "manager_review"
        decided_by = ""
    else:
        decision = "approved"
        decided_by = "AUTO-001"
    
    # Step 9: Return result
    return {
        "decision": decision,
        "decided_by": decided_by,
        "checks": checks
    }
