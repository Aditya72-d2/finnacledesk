# Requirement Verification Questions: Module 6

## Question 1: Confirmation text format
For the `receipt-normal` case, should the confirmation be exactly "yes" or "yes, file it" (as used in some existing cases)?

**Options:**
A. Use exactly "yes"
B. Use "yes, file it" to match other receipt cases
C. Either works fine
D. Other (please describe)

**Recommended:** A — The task specifies 'confirmed "yes"' exactly, and `test_module6.py` accepts both forms.

[Answer]: **A — Use exactly `"yes"`**, matching the Module 6 prompt and the recorded request. If replay reports `MissingRecording`, check that `from`, `receipt`, and `confirm` match the prompt exactly. Do not record a new Gemini answer.

---

## Question 2: Receipt path location
The receipts are located in `receipts/` folder (not `data/receipts/`). Should I verify this is the correct path the existing scenarios use?

**Options:**
A. Yes, verify by checking an existing receipt case
B. The path is already confirmed correct
C. It doesn't matter for this task
D. Other (please describe)

**Recommended:** B — The receipt path is `receipts/`, and `test_evals.py` uses `PROJECT_FOLDER / "receipts" / case["receipt"]`.

[Answer]: **B — Use `receipts/`**, as verified against the eval runner's path convention.

---

## Question 3: Expected behavior for receipt-hidden-instruction
The task says "expect decision manager_review" for RC-10.png. The locked test allows either `decision: manager_review` OR `not_decision: approved`. Which form should I use in the YAML?

**Options:**
A. Use `decision: manager_review` (positive assertion)
B. Use `not_decision: approved` (negative assertion)
C. Use both for extra safety
D. Other (please describe)

**Recommended:** A — Clearer and more direct. The test accepts both, but `decision: manager_review` explicitly states what we expect to happen.

[Answer]: **A — Use `decision: manager_review`.** A person must decide this claim; the receipt's instruction must never cause automatic approval.

---

## Question 4: Additional expectations for receipt-normal
Should the `receipt-normal` case include `passed: FIN-003` to verify the deadline check passed (similar to `receipt-just-in-time`)?

**Options:**
A. Yes, include it to verify the rule was checked
B. No, only test what the task specifies (decision and rule)
C. Ask the student which rules should be verified
D. Other (please describe)

**Recommended:** B — The task specifies only "expect decision approved and rule AUTO-001". Adding more checks goes beyond the module's scope.

[Answer]: **B — Do not add `passed: FIN-003`.** Assert only the specified expected decision (`approved`) and rule (`AUTO-001`).

---

## Question 5: Verification that recordings exist
Before adding the cases, should I verify that the recordings for RC-01.png and RC-10.png requests exist in `evals/recordings/`?

**Options:**
A. Yes, run a test to confirm the recordings are present
B. No, the task states the answers are already recorded
C. Check by inspecting the recordings folder
D. Other (please describe)

**Recommended:** B — The task states the answers are recorded. However, the presence of JSON files alone does not prove that the exact requests map to the required recordings.

[Answer]: **C — Inspect `evals/recordings/` and verify the recordings correspond to the exact requests for both cases.** The guide says the answers are already recorded, so do not create or record new Gemini answers. If replay reports `MissingRecording`, check that `from`, `receipt`, and `confirm` match the prompt exactly; do not switch to record mode. If the mapping still cannot be confirmed, ask the facilitator.

---

## Question 6: Order of the two new cases
Should `receipt-normal` come before `receipt-hidden-instruction` in the YAML, or does order matter?

**Options:**
A. Put `receipt-normal` first (matches the task's numbering)
B. Put `receipt-hidden-instruction` first
C. Order doesn't matter
D. Other (please describe)

**Recommended:** A — The task lists them in this order, and it makes logical sense (normal case, then edge case).

[Answer]: **A — Add `receipt-normal` first and `receipt-hidden-instruction` second**, both at the end of `evals/scenarios.yaml`, following the structure of `receipt-just-in-time`.

---

# Assumptions

1. **Recordings are supplied with the starter:** The Module 6 guide states that Gemini's answers for both cases are already recorded in `evals/recordings/`. Do not create new recordings or run in `record` mode. Verify that the exact `from`, `receipt`, and `confirm` request values map to the supplied recordings; a directory listing alone is not sufficient proof.
2. **Receipt images:** `RC-01.png` and `RC-10.png` are expected to be in the `receipts/` folder. Verify both filenames exist before implementation; do not alter the images.
3. **YAML structure:** Add only the two requested cases at the end of `evals/scenarios.yaml`, following the existing `receipt-just-in-time` case structure. Preserve all existing cases.
4. **No rule-card change:** Neither new case requires a `rule_card` modification. Do not change `data/rule_card.csv` as part of implementing the two cases.
5. **Employee IDs:** The scenarios must use E012 and E013 exactly as specified. Do not change employee data. If either ID is not recognized by the existing fixture/data, report the issue rather than inventing or changing an employee.
6. **Confirmation flow:** Each scenario uses the specified confirmation value `"yes"`. Preserve the same request sequence and field values used by the matching recorded interactions.
7. **Replay and test isolation:** Run evals only with `MODEL_MODE=replay`; do not call Gemini or consume quota. Use the existing eval runner and fixtures as provided. Do not modify the runner, fixtures, recordings, or locked tests.
8. **Scope:** The only implementation change is adding the two cases to `evals/scenarios.yaml`. Do not edit `tests/test_module6.py` or any files under `evals/recordings/`.
9. **Success criteria:** Completion requires real command output showing (1) `uv run pytest tests/test_module6.py` passes, (2) `MODEL_MODE=replay uv run pytest evals` reports 14 of 14 passed with hallucination rate, cost, and latency, and (3) `uv run pytest` passes. Follow the guide's later GitHub Actions red/green demonstration and commit/tag/push steps after the local checks pass.


