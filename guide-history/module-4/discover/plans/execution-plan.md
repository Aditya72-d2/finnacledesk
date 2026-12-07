# Module 4: Execution Plan

## Files to Change

### claim_rules.py (modify)
Replace the `raise NotImplementedError` in `decide_claim()` with the implementation of the three rules:
- FIN-001: Meal limit check by grade
- FIN-003: 30-day deadline check
- FIN-008: Duplicate detection

The function signature, docstring, and imports remain unchanged.

## Files Not Changing

The following files are given and must not be modified:
- `tests/test_module4.py` — locked test file
- `claim_decision.py` — calls decide_claim and adds desk guardrails
- `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py` — receipt processing and database
- `data/rule_card.csv` — rule configuration
- `data/employees.csv` — employee data

## Implementation Order

1. **Build the duplicate-detection set** from `earlier_claims` (once, at function start)
2. **Evaluate FIN-001** (meal limit): check if grade has a known limit and amount is at or under it
3. **Evaluate FIN-003** (deadline): parse expense_date string to date, calculate age, check against 30 days
4. **Evaluate FIN-008** (duplicate): normalize vendor, check if (vendor, date) pair is in the set
5. **Determine the final decision** using priority order: FIN-008 → FIN-003 → FIN-001 → all pass
6. **Return the result dict** with decision, decided_by, and checks

## Tests to Run

After implementation:
1. `uv run pytest tests/test_module4.py` — the locked tests for this module (11 tests)
2. `uv run pytest` — all tests including earlier modules
3. `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` — end-to-end test (should give "Approved automatically (AUTO-001)")
4. `uv run check.py` — lint and format checks

## What We Will Not Do

- Change the function signature or docstring
- Add extra parameters or configuration
- Modify the test file or add assertions to it
- Add logging, print statements, or debug output
- Change how `claim_decision.py` calls the function
- Modify the rule card or employees CSV
- Add new files (beyond optional extra test files)

This is a small, focused change: one function in one file, tested by the locked test suite.
