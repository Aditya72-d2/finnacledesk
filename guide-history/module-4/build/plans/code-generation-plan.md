# Module 4: Code Generation Plan

## Overview
Replace the `raise NotImplementedError` in `decide_claim()` in `claim_rules.py` with the implementation of three financial rules. The function evaluates all three checks, records them, then determines the final decision by priority.

## Step-by-Step Implementation

### ☑ Step 1: Helper function for vendor normalization
Create a helper function `_normalize_vendor(vendor: str) -> str` that:
- Strips leading and trailing whitespace using `.strip()`
- Converts to lowercase using `.lower()`
- Collapses multiple consecutive spaces to single space using `.split()` then `" ".join()`

**Example:** `_normalize_vendor("  Cafe  Aroma ")` returns `"cafe aroma"`

**Why:** This logic is used twice (once to build the set, once to check the current claim), so extracting it avoids duplication and mistakes.

### ☑ Step 2: Helper function for formatting rupees
Create a helper function `_format_rupees(amount: float) -> str` that:
- Returns `"₹{amount:,.0f}"` to format as whole rupees with comma separators

**Example:** `_format_rupees(2500.0)` returns `"₹2,500"`, `_format_rupees(1200.0)` returns `"₹1,200"`

**Why:** Check descriptions should show amounts in a readable format with the rupee symbol and comma separators. All meal claim amounts in this module are whole rupees, so decimal formatting is not needed.

### ☑ Step 3: Build the duplicate-detection set
At the start of `decide_claim()`, before any checks:
- Create an empty set: `earlier_set = set()`
- Loop through `earlier_claims`: `for ec in earlier_claims:`
- For each claim, normalize the vendor and extract the expense_date string
- Add the tuple `(normalized_vendor, expense_date)` to the set

**Code pattern:**
```python
earlier_set = set()
for ec in earlier_claims:
    normalized = _normalize_vendor(ec["vendor"])
    earlier_set.add((normalized, ec["expense_date"]))
```

**Why:** Building the set once makes each duplicate lookup O(1), keeping the function fast even with many earlier claims.

### ☑ Step 4: Evaluate FIN-001 (meal limit by grade)
Extract values from the claim:
- `grade = claim["grade"]`
- `amount = claim["amount"]`
- `meal_limits = rules["meal_limit"]`

Check if the grade has a known limit:
- `limit = meal_limits.get(grade)` (returns `None` if grade not in dict)

Determine if the check passes:
- If `limit is None`: check fails (no known limit)
- If `amount <= limit`: check passes
- Otherwise: check fails (over the limit)

Build the check description for the `"checked"` field:
- If limit is None: `f"grade {grade or '(empty)'}, no limit found"`
- Otherwise: `f"{_format_rupees(amount)} against the grade {grade} limit of {_format_rupees(limit)}"`

Create the check dict:
```python
check_fin001 = {
    "rule_id": "FIN-001",
    "name": "Meal limit for grade",
    "checked": <description>,
    "passed": <True or False>
}
```

### ☑ Step 5: Evaluate FIN-003 (30-day deadline)
Parse the expense date:
- `expense_date = date.fromisoformat(claim["expense_date"])`
- `today` is already a date object (function parameter)

Calculate the age in days:
- `age_days = (today - expense_date).days`

Determine if the check passes:
- If `0 <= age_days <= 30`: check passes (within the deadline)
- Otherwise: check fails (either too old or future-dated)

Build the check description:
- `f"{age_days} days old (expense date {claim['expense_date']}, today {today})"`

Create the check dict:
```python
check_fin003 = {
    "rule_id": "FIN-003",
    "name": "Within 30 days",
    "checked": <description>,
    "passed": <True or False>
}
```

**Why:** We calculate age as `(today - expense_date).days`, which gives the number of complete days between the two dates. This matches the test expectation that exactly 30 days passes (age_days = 30 passes), and 31 days fails. Future-dated expenses (negative age) also fail this check because they're not "within 30 days old" - they haven't occurred yet.

### ☑ Step 6: Evaluate FIN-008 (duplicate detection)
Normalize the current claim's vendor:
- `normalized_vendor = _normalize_vendor(claim["vendor"])`

Check if the (vendor, date) pair exists in the earlier_set:
- `is_duplicate = (normalized_vendor, claim["expense_date"]) in earlier_set`

Determine if the check passes:
- If `is_duplicate` is True: check fails
- Otherwise: check passes

Build the check description:
- `f"vendor '{claim['vendor']}' on {claim['expense_date']}"`

Create the check dict:
```python
check_fin008 = {
    "rule_id": "FIN-008",
    "name": "Not a duplicate",
    "checked": <description>,
    "passed": <True or False>
}
```

### ☑ Step 7: Collect all checks in order
Create the checks list:
```python
checks = [check_fin001, check_fin003, check_fin008]
```

**Why:** The requirements specify checks must be in this exact order: FIN-001, FIN-003, FIN-008.

### ☑ Step 8: Determine final decision by priority
Apply the decision logic in this priority order:

1. **If FIN-008 failed** (duplicate):
   - `decision = "refused"`
   - `decided_by = "FIN-008"`

2. **Otherwise, if FIN-003 failed AND age_days > 30** (overdue expense):
   - `decision = "refused"`
   - `decided_by = "FIN-003"`

3. **Otherwise, if FIN-003 failed AND age_days < 0** (future-dated expense):
   - `decision = "manager_review"`
   - `decided_by = ""` (empty string for manager_review)

4. **Otherwise, if FIN-001 failed** (over limit or no limit):
   - `decision = "manager_review"`
   - `decided_by = ""` (empty string for manager_review)

5. **Otherwise** (all three passed):
   - `decision = "approved"`
   - `decided_by = "AUTO-001"` (AUTO-001 is used only for automatic approval)

**Code pattern:**
```python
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
```

**Why:** This separates evaluation (all checks are always recorded) from decision priority (which failed check determines the outcome). Duplicates are refused (FIN-008). Overdue expenses (past 30 days) are refused (FIN-003). Future-dated expenses are not classified as overdue, so they're treated as unclear cases that go to manager_review, consistent with the principle that anything not clearly fine goes to a person. Meal limit failures also go to manager_review. The `decided_by` field is an empty string for `manager_review` (no specific rule triggered the review or the case is ambiguous), and `AUTO-001` is reserved exclusively for automatic approval when all three checks pass.

### ☑ Step 9: Return the result dict
Return the dict with three keys:
```python
return {
    "decision": decision,
    "decided_by": decided_by,
    "checks": checks
}
```

## Complete Function Structure

```
def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """(existing docstring unchanged)"""
    
    # Helper functions (defined inside decide_claim or as module-level functions)
    def _normalize_vendor(vendor: str) -> str:
        ...
    
    def _format_rupees(amount: float) -> str:
        ...
    
    # Step 3: Build duplicate-detection set
    earlier_set = set()
    for ec in earlier_claims:
        ...
    
    # Step 4: Evaluate FIN-001 (meal limit)
    grade = claim["grade"]
    amount = claim["amount"]
    ...
    check_fin001 = {...}
    
    # Step 5: Evaluate FIN-003 (deadline)
    expense_date = date.fromisoformat(claim["expense_date"])
    age_days = (today - expense_date).days
    ...
    check_fin003 = {...}
    
    # Step 6: Evaluate FIN-008 (duplicate)
    normalized_vendor = _normalize_vendor(claim["vendor"])
    is_duplicate = (normalized_vendor, claim["expense_date"]) in earlier_set
    ...
    check_fin008 = {...}
    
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
    return {"decision": decision, "decided_by": decided_by, "checks": checks}
```

## Edge Cases Handled

1. **Empty grade string:** `meal_limits.get("")` returns `None`, check fails, goes to manager_review with `decided_by = ""`
2. **Unknown grade:** `meal_limits.get("4")` returns `None`, check fails, goes to manager_review with `decided_by = ""`
3. **Amount exactly at limit:** `2500 <= 2500` is True, check passes
4. **Amount one over limit:** `2501 <= 2500` is False, check fails, goes to manager_review with `decided_by = ""`
5. **Exactly 30 days old:** `age_days = 30`, `0 <= 30 <= 30` is True, check passes
6. **31 days old (overdue):** `age_days = 31`, check fails, refused with `decided_by = "FIN-003"`
7. **Future-dated expense:** `age_days < 0` (e.g., -5), check fails, goes to manager_review with `decided_by = ""` (not classified as overdue, treated as unclear)
8. **Vendor with extra spaces:** `"Cafe  Aroma "` normalized to `"cafe aroma"`, matches `"CAFE AROMA"` normalized to `"cafe aroma"`
9. **Multiple failures (duplicate + overdue):** Duplicate wins, refused with `decided_by = "FIN-008"`
10. **Multiple failures (duplicate + future):** Duplicate wins, refused with `decided_by = "FIN-008"`

## Verification After Implementation

After writing the code, verify by running:
1. `uv run pytest tests/test_module4.py -v` — should show 11 passed
2. Check that no test names appear in failed or error output
3. Read any assertion errors to understand what the test expected vs what was returned

## Notes

- The helpers `_normalize_vendor` and `_format_rupees` can be defined as nested functions inside `decide_claim()` (starting with underscore to show they're internal) or as module-level private functions above `decide_claim()`.
- Do not add type hints to the helper functions unless the existing code already uses them consistently.
- Do not add logging, print statements, or debug output.
- Keep the existing docstring and imports unchanged.
- The `date` import is already present at the top of the file: `from datetime import date`.
