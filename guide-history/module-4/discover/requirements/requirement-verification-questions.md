# Module 4: Requirements Verification Questions

## Question 1: Date comparison boundary
When comparing expense date to today for the 30-day rule, should we count the expense date itself, or only full days before it?

Example: If today is Dec 9 and the expense is Nov 9, that's 30 calendar days apart. Does this pass or fail?

A. Passes (30 days counts as "at most 30 days old")  
B. Fails (must be 29 days or less)  
C. Other (please describe)

**Recommended:** A — the tests show Nov 9 when today is Dec 9 passes, and Nov 8 fails, which is "at most 30 days" inclusive.

**Reason:** The test `test_thirty_days_old_passes` uses expense_date "2026-11-09" with today as "2026-12-09", exactly 30 days, and expects it to pass.

[Answer]: **A. Passes (30 days counts as "at most 30 days old").**

The age is calculated as the course date (`today`) minus the expense date. Exactly 30 calendar days passes. An expense that is 31 days old fails FIN-003 and is refused under FIN-003.



## Question 2: Vendor normalization details
When comparing vendor names to find duplicates, which of these pairs should match?

- "Cafe Aroma" vs "CAFE AROMA" — same words, different case
- "Cafe  Aroma" (two spaces) vs "Cafe Aroma" (one space)
- "Cafe Aroma " (trailing space) vs "Cafe Aroma"
- "Café Aroma" (accented e) vs "Cafe Aroma"

A. Only case-insensitive match (first case matches, others don't)  
B. Case-insensitive and collapse all whitespace to single spaces, strip leading/trailing (first three match)  
C. All four should match (also normalize accents)  
D. Other (please describe)

**Recommended:** B — the docstring says "ignoring capitals and extra spaces", and the test shows "Cafe  Aroma " (extra and trailing spaces) matching "CAFE AROMA".

**Reason:** The test `test_a_duplicate_is_refused_by_fin_008` uses "Cafe  Aroma " (with extra spaces and trailing space) as the new claim and "CAFE AROMA" in earlier_claims, and expects them to match.

[Answer]: **B. Case-insensitive and collapse all whitespace to single spaces, stripping leading and trailing whitespace.**

Normalize both vendor names by removing leading/trailing whitespace, collapsing consecutive whitespace to one space, and comparing without regard to capitals. Thus, the first three pairs match. Do not normalize accents: "Café Aroma" and "Cafe Aroma" are not treated as the same vendor.

Build a set of `(vendor, date)` pairs once from `earlier_claims` and use it for duplicate lookups.



---

## Question 3: Check result detail level
Each check must record what was compared. How much detail is needed?

A. Just the rule name, e.g., "meal limit"  
B. The values being compared, e.g., "₹2600 against limit ₹2500 for grade 3"  
C. Keep it simple, e.g., "amount 2600, grade 3, limit 2500"  
D. Other (please describe)

**Recommended:** C — enough to verify the check without formatting complexity. The test only checks that `check["checked"]` is truthy (not empty) and doesn't specify a format.

**Reason:** The test `test_each_check_says_what_was_compared` only asserts `check["checked"] and isinstance(check["passed"], bool)`, so any non-empty string describing what was compared is acceptable.

[Answer]: **B. Record the values being compared in plain words, with amounts formatted as whole rupees with commas.**

For example: `₹1,200 against the grade 3 limit of ₹2,500`.

Each check's `checked` field should explain what was compared, not merely name the rule.


---

## Question 4: Multiple failures priority
If a claim fails both the duplicate check (FIN-008) and the deadline check (FIN-003), which decided_by should be returned?

A. FIN-008 (duplicate check)  
B. FIN-003 (deadline check)  
C. Both, comma-separated  
D. Other (please describe)

**Recommended:** A — the test `test_a_duplicate_wins_over_the_deadline` shows a claim that is both a duplicate and past the deadline should return decided_by "FIN-008".

**Reason:** The docstring says "refused with decided_by FIN-008 if a duplicate, else FIN-003 if past the deadline", and the test confirms duplicate takes priority.

[Answer]:**A. FIN-008 (duplicate check).**

If a claim is both a duplicate and past the deadline, refuse it with `decided_by = "FIN-008"`. The duplicate rule takes priority over FIN-003.



---

## Question 5: Empty or missing grade handling
If the employee's grade is an empty string or not in the meal_limit dictionary, what should happen?

A. Refuse the claim  
B. Send to manager_review  
C. Approve it (no limit applies)  
D. Other (please describe)

**Recommended:** B — the docstring says "anything not clearly fine goes to 'manager_review'", and the test `test_no_known_limit_for_the_grade_goes_to_the_manager` confirms this for empty grade.

**Reason:** A missing or unknown grade means we can't verify the meal limit, so it's not "clearly fine" and should go to manager review, not approval.

[Answer]:**B. Send to `manager_review`.**

If the grade is empty, missing, or has no meal limit on the rule card, the system cannot verify that the claim is within the limit. It must go to a manager and must never be automatically approved for this reason.



---

## Question 6: Exact limit matching
If the amount exactly equals the meal limit for the grade, should it pass or go to manager review?

A. Pass (at or under the limit is fine)  
B. Manager review (only under the limit passes)  
C. Other (please describe)

**Recommended:** A — the test `test_exactly_at_the_meal_limit_passes` shows amount 2500 for grade 3 (limit 2500) should be approved.

**Reason:** The docstring says "amount at or under the limit for the employee's grade passes", so exact match passes.

[Answer]:**A. Pass (at or under the limit is fine).**

An amount exactly equal to the employee's grade limit passes FIN-001. An amount one rupee over the limit goes to `manager_review`.

---


## Assumptions

1. **Date objects:** The `expense_date` field in the claim dict is a string in "YYYY-MM-DD" format and needs to be converted to a date object for comparison. The `today` parameter is already a date object.

2. **Earlier claims format:** Each item in `earlier_claims` has at least "vendor" (string) and "expense_date" (string in "YYYY-MM-DD" format). We'll extract only these two fields to build the duplicate-detection set.

3. **Return structure:** The function must return all three keys: "decision", "decided_by", and "checks". The "checks" list must contain exactly three check dicts in order: FIN-001, FIN-003, FIN-008.

4. **Check dict structure:** Each check dict has four keys: "rule_id" (string), "name" (string), "checked" (string describing what was compared), "passed" (boolean).

5. **Decision values:** Only three valid decision values: "approved", "refused", "manager_review".

6. **Case sensitivity:** Python string methods `.lower()` and `.strip()` plus splitting/joining on whitespace will handle the vendor normalization.


## Additional requirements from the Module 4 guide

- Evaluate and record all three checks in this order: FIN-001, FIN-003, FIN-008.
- FIN-001: an amount at or under the known grade limit passes; an amount over the limit or a grade with no known limit must not be automatically approved and goes to manager review unless a refusal rule takes priority.
- FIN-003: compare the expense date with the course date supplied as `APP_NOW`; 30 days passes and 31 days fails.
- FIN-008: identify a duplicate using the normalized vendor and the same expense date. Build the set of `(vendor, date)` pairs once from `earlier_claims`.
- If FIN-008 and FIN-003 both fail, the claim is refused under FIN-008.
- If all three rules pass, `decided_by` is `AUTO-001`.
- Keep `decide_claim()` pure: use only its arguments; do not read files, access the database, read the system clock, or call an AI model.
- The Module 4 guide says to change only `claim_rules.py` for the implementation. Do not modify the locked `tests/test_module4.py`.

