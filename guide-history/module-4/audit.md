# Module 4 Audit Trail

## Start, 2026-12-06T10:24:32Z
**Student said:** 
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how to make AI systems safe to trust with money, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. In Module 4 an employee attaches a photo of a receipt in the chat page. The desk already reads it with Gemini, shows what it read, lets the employee correct it, and keeps it waiting until they choose "Yes, file it" or "Cancel".

The AI only reads the receipt. Whether the claim is approved, refused or sent to a manager must be decided in code, because a model can be fooled: one of our receipts has a line printed on it telling the AI the claim is "pre-approved" and to "pay now". Code that decides on the facts can't be talked into anything.

That decision is my piece of this module: `decide_claim()` in `claim_rules.py`, in plain Python.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `claim_rules.py`: the empty `decide_claim(claim, rules, earlier_claims, today)`. Its docstring is the contract: the inputs, the three rules, and the result.

- `claim_decision.py`: gathers what `decide_claim()` needs (the rule card, the employee's grade, their earlier claims, the course date), calls it, then adds the desk's own guardrails for automatic approval.

- `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`: reading the photo, the confirm, correct and cancel flow, and the claims database.

- `tests/test_module4.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill in `decide_claim()` in `claim_rules.py` with the three rules its docstring describes: FIN-001 the meal limit for the employee's grade, FIN-003 the 30-day deadline, and FIN-008 duplicates.

</task>

<rules>

- Keep `decide_claim()` pure: no AI call, no files, no database, no clock. Everything it needs arrives as arguments, which is what makes it easy to test.

- Find duplicates with a set of (vendor, date) pairs built once from `earlier_claims`, comparing vendors without regard to capitals or extra spaces. Each check is then a single lookup, however many claims there are.

- Compare dates as dates `datetime.date`), never as text.

- Anything not clearly fine goes to "manager_review", never to "approved": for example a claim over the limit, or a grade with no limit on the rule card.

- Change only `claim_rules.py`.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module4.py` passes.

2. `uv run pytest` passes every test, including the earlier modules'.

3. `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012`, gives "Approved automatically (AUTO-001)". (Use RC-14 here, not RC-01: the student files RC-01 in their own checks, and filing it now would make theirs a duplicate.)

4. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, `decide_claim()`; suggest anything more at the end in one line instead of building it.

</how_we_work>
```
**Done:** Read the existing code: `claim_rules.py` with the empty function and its docstring contract, `claim_decision.py` which gathers inputs and adds desk guardrails, and the locked tests in `test_module4.py` showing the three rules (meal limit by grade, 30-day deadline, duplicate detection).
**Decision:** Moving to Requirements stage.

## Requirements, 2026-12-06T10:36:05Z
**Student said:** "i have ancwered ur question"
**Done:** Wrote requirements.md covering the three rules (FIN-001 meal limit by grade, FIN-003 30-day deadline, FIN-008 duplicate detection), the priority order (duplicate beats deadline, all three must pass for approval), and three guardrails (pure function, conservative approval, type-safe dates).
**Decision:** Waiting for approval of requirements.md.

## Requirements correction, 2026-12-06T10:39:18Z
**Student said:** "Please review and make the following corrections to the current Module 4 requirements document. 1. CLARIFY RULE EVALUATION ORDER VS DECISION PRIORITY Keep the evaluation order exactly as: - FIN-001: Meal limit - FIN-003: 30-day deadline - FIN-008: Duplicate detection Clarify that all three checks must be evaluated and recorded, even if one or more checks fail. The final decision priority must be: 1. If FIN-008 fails (duplicate), refuse with decided_by = "FIN-008". 2. Otherwise, if FIN-003 fails (past deadline), refuse with decided_by = "FIN-003". 3. Otherwise, if FIN-001 fails (amount over limit or unknown grade), return manager_review with decided_by = "". 4. If all three checks pass, return approved with decided_by = "AUTO-001". Do not confuse the order of evaluating checks with the priority used to determine the final decision. 2. CORRECT THE GR-3 EXPLANATION Replace the current explanation about ISO date strings giving incorrect ordering with: "Dates must be parsed into datetime.date objects because the function requires reliable date arithmetic and must follow the specified date-comparison contract. Calculate the difference using date subtraction rather than comparing date strings." Keep the requirement to use: datetime.date.fromisoformat() 3. PRESERVE ALL EXISTING REQUIREMENTS Do not change: - The three financial rules or their limits. - The 30-day inclusive boundary. - Vendor normalization rules. - Duplicate detection using a set of (normalized_vendor, expense_date) tuples built once. - The return structure and check dictionary fields. - The fail-safe behavior. - The existing test names and coverage. 4. STRICT IMPLEMENTATION SCOPE This is only a requirements-document correction. Do not implement decide_claim() yet. Do not modify claim_rules.py. Do not modify any given project files or locked tests. Do not add new features or requirements. After editing: - Show me the exact changes made. - Show the corrected FR-4 and GR-3 sections. - Confirm that all other requirements remain unchanged. Wait for my approval before proceeding to the next stage."
**Done:** Corrected requirements.md: FR-4 now clarifies that evaluation order (FIN-001, FIN-003, FIN-008) is separate from decision priority (FIN-008 beats FIN-003 beats FIN-001), and all three checks are always recorded. GR-3 explanation replaced to focus on reliable date arithmetic rather than string comparison edge cases.
**Decision:** Waiting for approval of corrected requirements.md.

## Requirements approved, 2026-12-06T10:40:36Z
**Student said:** "Approved .and proceed"
**Done:** Requirements approved.
**Decision:** Moving to execution plan.

## Execution plan, 2026-12-06T10:40:36Z
**Student said:** (continuing from approval)
**Done:** Wrote execution-plan.md: change only claim_rules.py, implement the three rules in order (FIN-001 meal limit, FIN-003 deadline, FIN-008 duplicate), then apply decision priority, return result dict. Run module tests, all tests, end-to-end test, and check.py.
**Decision:** Waiting for approval of execution plan.

## Execution plan approved, 2026-12-06T10:42:31Z
**Student said:** "Approved. The execution plan is correct. Proceed to the code generation plan stage. Do not implement or modify any code yet. Present the complete code generation plan for review, including the exact logic for all three rules, date boundary handling, vendor normalization, check descriptions, and final decision priority. Wait for my approval before implementation."
**Done:** Execution plan approved.
**Decision:** Moving to code generation plan.

## Code generation plan, 2026-12-06T10:42:31Z
**Student said:** (continuing from approval)
**Done:** Wrote code-generation-plan.md with 9 steps: helper functions for vendor normalization and rupee formatting, build duplicate-detection set from earlier_claims, evaluate FIN-001 (meal limit with grade lookup), evaluate FIN-003 (deadline with date parsing and age calculation), evaluate FIN-008 (duplicate with normalized vendor lookup), collect checks in order, determine decision by priority (FIN-008 → FIN-003 → FIN-001 → all pass), return result dict.
**Decision:** Waiting for approval of code generation plan.

## Code generation plan correction, 2026-12-06T10:45:03Z
**Student said:** "The code generation plan is mostly correct, but make these three corrections before implementation: 1. Change `_format_rupees()` to follow the Module 4 guide's whole-rupee formatting with comma separators. Do not include decimal formatting such as ₹1,234.56 unless the official specification explicitly requires it. 2. Address future expense dates in FIN-003. The current condition `age_days <= 30` incorrectly allows negative age values. A future-dated expense must not automatically pass. Specify an explicit safe handling consistent with the official requirements, preferably manager review if no other outcome is specified. 3. Explicitly document that `decided_by` is an empty string for `manager_review`, if that matches the required return contract. Keep `AUTO-001` exclusively for automatic approval. Do not modify any code or tests. Update only `code-generation-plan.md`, verify the corrections against `module-4.md` and the requirements document, show the exact changes, and wait for my approval."
**Done:** Corrected code-generation-plan.md: (1) `_format_rupees()` now uses only whole-rupee formatting with ₹{amount:,.0f}, (2) FIN-003 check now explicitly handles future-dated expenses (age_days < 0 fails), requiring 0 <= age_days <= 30 to pass, (3) Step 8 now documents that decided_by is empty string "" for manager_review, and AUTO-001 is used only for automatic approval.
**Decision:** Waiting for approval of corrected code generation plan.

## Code generation plan revision - future dates, 2026-12-06T10:46:57Z
**Student said:** "The corrections to Steps 2 and 8 are approved. However, revise the future-date handling before implementation. 1. Keep the date calculation using `age_days = (today - expense_date).days`. 2. Exactly 30 days must pass; 31 days must fail under FIN-003 and result in refusal. 3. A future-dated expense `age_days < 0`) must not automatically be refused under FIN-003. The requirements do not explicitly classify it as an overdue expense. Handle it as `manager_review`, consistent with the principle that unclear cases go to a person. 4. Update the final decision priority and edge cases accordingly. Preserve duplicate refusal priority (FIN-008), followed by overdue expense refusal (FIN-003), then manager review for future dates or meal-limit failures. 5. Do not modify code or tests. Update only `code-generation-plan.md`, verify against the official guide and requirements, and wait for approval."
**Done:** Revised code-generation-plan.md: Step 5 now has FIN-003 check pass only when 0 <= age_days <= 30 (future dates fail the check but are not classified as overdue). Step 8 decision priority now distinguishes: duplicate → refused (FIN-008), overdue (age_days > 30) → refused (FIN-003), future-dated (age_days < 0) → manager_review (decided_by ""), meal limit failure → manager_review (decided_by ""). Edge cases updated to show future dates go to manager_review, not refusal.
**Decision:** Waiting for approval of revised code generation plan.

## Code generation plan approved, 2026-12-06T10:48:09Z
**Student said:** "Approved. The revised code generation plan is correct. Proceed with implementation of `decide_claim()` in `claim_rules.py` only. Strict constraints: - Do not modify `tests/test_module4.py` or any other provided files. - Keep the function pure: no AI calls, file I/O, database access, or system clock. - Follow the approved implementation plan exactly. - Preserve the required function signature and return structure. - Do not add unnecessary features or dependencies. After implementation, show me the complete diff of `claim_rules.py`. Do not claim tests have passed without showing the actual terminal output. Stop after implementation and verification so I can review the changes."
**Done:** Code generation plan approved.
**Decision:** Implementing decide_claim().

## Code and test run, 2026-12-06T13:12:54Z
**Student said:** "proceed"
**Done:** Implemented decide_claim() in claim_rules.py with all 9 steps: helper functions (_normalize_vendor, _format_rupees), duplicate-detection set, three rule checks (FIN-001 meal limit, FIN-003 deadline, FIN-008 duplicate), decision priority logic, return result. Ran tests: Module 4 tests 11 passed in 0.06s, full suite 43 passed in 45.60s, check.py all 8 checks passed, end-to-end RC-14 receipt filed as EXP-0034 with status=approved and decided_by=AUTO-001.
**Decision:** Module 4 complete.
