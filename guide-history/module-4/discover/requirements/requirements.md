# Module 4: Requirements

## Goal
Implement `decide_claim()` in `claim_rules.py` to decide whether an employee's expense claim is approved automatically, refused, or sent to manager review, using three financial rules applied in code. The function must be pure (no AI calls, file reads, database queries, or system clock) so it's easy to test and impossible to manipulate through prompt injection.

## Functional Requirements

### FR-1: Check meal limit by grade (FIN-001)
The function checks whether the claim amount is at or under the meal limit for the employee's grade from the rule card:
- Grade 1: ₹1,500
- Grade 2: ₹2,000  
- Grade 3: ₹2,500

An amount exactly equal to the limit passes. An amount one rupee over the limit fails. If the grade is empty, unknown, or has no limit in the rules dict, the claim cannot be verified as "clearly fine" and must go to manager review.

**Test:** `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`.

### FR-2: Check the 30-day deadline (FIN-003)
The function compares the claim's expense date with the business date (`today` argument) to verify the expense is at most 30 calendar days old. An expense exactly 30 days old passes. An expense 31 days old is refused with `decided_by = "FIN-003"`.

Dates must be compared as `datetime.date` objects, never as text strings. The `expense_date` field in the claim dict is a string in "YYYY-MM-DD" format and must be parsed to a date.

**Test:** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`.

### FR-3: Detect duplicate claims (FIN-008)
The function checks whether the employee has already filed a claim with the same vendor on the same expense date. Vendor names are normalized: leading and trailing whitespace is stripped, consecutive spaces are collapsed to one space, and comparison is case-insensitive. Accents are not normalized: "Café Aroma" and "Cafe Aroma" are treated as different vendors.

Build a set of `(normalized_vendor, expense_date)` tuples once from `earlier_claims` at the start of the function. Each duplicate check is then a single set lookup, making the function efficient regardless of how many earlier claims exist.

A duplicate is refused with `decided_by = "FIN-008"`.

**Test:** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`.

### FR-4: Evaluate all checks, then decide by priority
The three rules are evaluated in this order: FIN-001 (meal limit), FIN-003 (deadline), FIN-008 (duplicate). All three checks must be evaluated and recorded, even if one or more checks fail.

After evaluating all three checks, the final decision is determined by priority:
1. If FIN-008 fails (duplicate), refuse with `decided_by = "FIN-008"`.
2. Otherwise, if FIN-003 fails (past deadline), refuse with `decided_by = "FIN-003"`.
3. Otherwise, if FIN-001 fails (amount over limit or unknown grade), return `manager_review` with `decided_by = ""`.
4. If all three checks pass, return `approved` with `decided_by = "AUTO-001"`.

This separation means all checks are always recorded in the checks list, but the decision logic looks at the results in priority order to determine which rule governs the final outcome.

**Test:** `test_a_duplicate_wins_over_the_deadline`, `test_a_claim_that_passes_all_three_rules_is_approved`.

### FR-5: Return detailed check information
The function returns a dict with three keys:
- `"decision"`: one of `"approved"`, `"refused"`, or `"manager_review"`
- `"decided_by"`: the rule ID (`"AUTO-001"`, `"FIN-003"`, `"FIN-008"`) or `""` for manager review
- `"checks"`: a list of three check dicts, one per rule, in order: FIN-001, FIN-003, FIN-008

Each check dict has:
- `"rule_id"`: the rule identifier (string)
- `"name"`: a short description of the rule (string)
- `"checked"`: what was compared, in plain words with values formatted (e.g., "₹1,200 against the grade 3 limit of ₹2,500")
- `"passed"`: True if the check passed, False if it failed (boolean)

**Test:** `test_each_check_says_what_was_compared`.

## Guardrails

### GR-1: Pure function — no side effects or external dependencies
`decide_claim()` receives everything it needs as arguments and performs no I/O:
- No AI model calls
- No file reads or writes
- No database queries
- No system clock access (the business date is passed as `today`)

This makes the function deterministic, easy to test with no setup, and impossible to manipulate through prompt injection or external data changes.

**How enforced:** Code review and test inspection. The locked tests in `test_module4.py` run with no keys, files, or database, proving the function needs none of them.

### GR-2: Conservative approval — anything unclear goes to a person
Automatic approval requires all three rules to pass clearly. If any check fails or cannot be evaluated (for example, no known meal limit for the grade), the claim must not be approved automatically:
- Over the limit or no limit → manager review
- Past the deadline → refused (FIN-003)
- Duplicate → refused (FIN-008)

A claim is never approved if the facts are ambiguous or the rules cannot be fully verified.

**How enforced:** Code logic requires all three checks to pass for `decision = "approved"`. Tests confirm that edge cases (no grade, over limit by one rupee) go to manager review, not approval.

### GR-3: Date comparison is type-safe
Dates must be parsed into `datetime.date` objects because the function requires reliable date arithmetic and must follow the specified date-comparison contract. Calculate the difference using date subtraction rather than comparing date strings.

**How enforced:** Parse `expense_date` from the claim dict using `datetime.date.fromisoformat()` before comparing with `today`. Tests use date objects and will fail if string comparison is used.

## How Requirements Are Tested

| Requirement | Test |
|---|---|
| FR-1: Meal limit by grade | `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager` |
| FR-2: 30-day deadline | `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003` |
| FR-3: Duplicate detection | `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate` |
| FR-4: Priority order | `test_a_duplicate_wins_over_the_deadline`, `test_a_claim_that_passes_all_three_rules_is_approved` |
| FR-5: Check detail | `test_each_check_says_what_was_compared` |
| GR-1: Pure function | All tests run with no environment setup, no keys, no database |
| GR-2: Conservative approval | Tests confirm edge cases go to manager review or refusal, never approval |
| GR-3: Type-safe dates | Tests use date objects; string comparison would fail multi-year cases |

The locked test file `tests/test_module4.py` provides complete coverage of the function's contract. All tests must pass before the module is complete.
