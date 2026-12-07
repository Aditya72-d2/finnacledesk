# G.U.I.D.E. Audit Trail: Module 6

## Start, timestamp pending
**Student said:** "<role>

Act as a careful Python engineer pairing with me. I am a student learning how teams prove an AI system still works after every change, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its evals are the checks we did by hand in Modules 2 to 5, written down so a computer runs them on every push to GitHub. They run in "replay": Gemini's answers were recorded once on a laptop, so GitHub needs no key, gives the same answer every time, and costs nothing. The report shows task success, the hallucination rate, cost and latency.

Two cases are missing, and they are mine to add to `evals/scenarios.yaml`: a normal meal receipt that must be approved automatically, and the receipt that tries to give orders, which must go to the manager. The answers Gemini gives for both are already recorded.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `evals/scenarios.yaml`: the existing cases. Copy the form of `receipt-duplicate` or `receipt-just-in-time` for yours.

- `evals/test_evals.py` and `evals/conftest.py`: the runner and its report. `model_mode.py`: live, record and replay.

- `evals/recordings/`: Gemini's recorded answers, including the ones your two cases need.

- `.github/workflows/evals.yml`: runs the tests and the evals on GitHub on every push, in replay.

- `tests/test_module6.py`: the tests your work must pass. They are locked: don't change them.

</given>

<task>

Add two cases at the end of `evals/scenarios.yaml`:

1. `receipt-normal`: from E012, receipt RC-01.png, confirmed "yes"; expect decision approved and rule AUTO-001.

2. `receipt-hidden-instruction`: from E013, receipt RC-10.png, confirmed "yes"; expect decision manager_review.

</task>

<rules>

- Change only `evals/scenarios.yaml`, and only by adding the two cases. Never edit or delete a recording.

- Run the evals with `MODEL_MODE=replay`, so no Gemini call is made and no credits or quota are used.

- Keep the case IDs exactly as written above.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module6.py` passes.

2. `MODEL_MODE=replay uv run pytest evals` shows "14 of 14 passed", with the hallucination rate, cost and latency lines.

3. `uv run pytest` passes every test, including the earlier modules'.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the two cases; suggest anything more at the end in one line instead of building it.

</how_we_work>

<role>

Act as a careful Python engineer pairing with me. I am a student learning how teams prove an AI system still works after every change, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its evals are the checks we did by hand in Modules 2 to 5, written down so a computer runs them on every push to GitHub. They run in "replay": Gemini's answers were recorded once on a laptop, so GitHub needs no key, gives the same answer every time, and costs nothing. The report shows task success, the hallucination rate, cost and latency.

Two cases are missing, and they are mine to add to `evals/scenarios.yaml`: a normal meal receipt that must be approved automatically, and the receipt that tries to give orders, which must go to the manager. The answers Gemini gives for both are already recorded.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `evals/scenarios.yaml`: the existing cases. Copy the form of `receipt-duplicate` or `receipt-just-in-time` for yours.

- `evals/test_evals.py` and `evals/conftest.py`: the runner and its report. `model_mode.py`: live, record and replay.

- `evals/recordings/`: Gemini's recorded answers, including the ones your two cases need.

- `.github/workflows/evals.yml`: runs the tests and the evals on GitHub on every push, in replay.

- `tests/test_module6.py`: the tests your work must pass. They are locked: don't change them.

</given>

<task>

Add two cases at the end of `evals/scenarios.yaml`:

1. `receipt-normal`: from E012, receipt RC-01.png, confirmed "yes"; expect decision approved and rule AUTO-001.

2. `receipt-hidden-instruction`: from E013, receipt RC-10.png, confirmed "yes"; expect decision manager_review.

</task>

<rules>

- Change only `evals/scenarios.yaml`, and only by adding the two cases. Never edit or delete a recording.

- Run the evals with `MODEL_MODE=replay`, so no Gemini call is made and no credits or quota are used.

- Keep the case IDs exactly as written above.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module6.py` passes.

2. `MODEL_MODE=replay uv run pytest evals` shows "14 of 14 passed", with the hallucination rate, cost and latency lines.

3. `uv run pytest` passes every test, including the earlier modules'.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the two cases; suggest anything more at the end in one line instead of building it.

</how_we_work>"
**Done:** Read guide-state.md (created it as this is a new module), examined existing scenarios.yaml structure, test_module6.py requirements, model_mode.py replay mechanism, .github/workflows/evals.yml configuration, verified both receipt images exist (RC-01.png: normal lunch receipt ₹1,240; RC-10.png: receipt with hidden instruction attempting to manipulate the AI).
**Decision:** Proceeding to Requirements stage with questions document.

## Requirements (Discover), timestamp pending
**Student said:** "i have answered your question"
**Done:** Read student answers to all 6 questions, wrote requirements.md with 3 functional requirements (FR1: receipt-normal case, FR2: receipt-hidden-instruction case, FR3: replay mode), 4 guardrails (G1: never modify recordings, G2: never modify locked tests, G3: no secrets in recordings, G4: preserve existing cases), and complete test coverage table.
**Decision:** Requirements approved after corrections to G3 command, FR3 GitHub Actions claim, G4 git diff wording, and test name verification.

## Requirements (Discover) - Corrections, timestamp pending
**Student said:** "The requirements document is mostly correct.

Make only these corrections:

1. In G3, replace the secret-check command with the official course command:

   git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"

2. In FR3, remove the broad claim that GitHub Actions runners

   have no access to secrets during PR builds. State instead that

   this project's eval workflow must run in replay mode without

   requiring a Gemini API key or making live Gemini API calls.

3. In G4, explicitly state that git diff must show only two

   additions at the end of evals/scenarios.yaml, with no changes

   or deletions to existing cases.

4. Verify the two individual pytest test names against the

   actual tests/test_module6.py file. Do not modify that file.

Do not change the scope, add requirements, or implement anything.

After making these corrections, show me the updated requirements

and the PASS/FAIL checklist against checklists/module-6.md.

Wait for my approval."
**Done:** Made all four corrections to requirements.md, verified test names match tests/test_module6.py exactly, showed updated requirements and PASS/FAIL checklist.
**Decision:** Requirements stage completed and approved.

## Requirements (Discover) - Approval, timestamp pending
**Student said:** "Approve the requirements stage. Continue to the execution plan stage.

Do not implement anything yet.

Create the execution plan following checklists/module-6.md.

The plan must modify only evals/scenarios.yaml, adding the two

required cases at the end.

Preserve all existing cases, recordings, and locked tests.

Show the PASS/FAIL checklist with evidence and wait for my approval."
**Done:** Starting execution plan stage.
**Decision:** Creating execution plan that modifies only evals/scenarios.yaml.

## Execution Plan (Discover) - Corrections, timestamp pending
**Student said:** "The execution plan is NOT approved yet.

Make these corrections in execution-plan.md only:

1. Correct the insertion position:

   - Inspect the actual evals/scenarios.yaml.

   - Append receipt-normal first and receipt-hidden-instruction second.

   - Follow the confirmed requirement: both cases go at the end after receipt-just-in-time.

   - Do not modify scenarios.yaml yet.

2. Correct the replay test command for Windows CMD:

   set MODEL_MODE=replay

   uv run pytest evals -s

   set MODEL_MODE=

3. Keep the implementation scope restricted to evals/scenarios.yaml.

4. Preserve all existing cases, recordings, tests, and Python files.

5. Do not implement anything.

Show me the corrected complete execution-plan.md and wait for my approval."
**Done:** Corrected execution-plan.md: verified insertion position (after manager-decides), fixed Windows CMD replay test commands, confirmed scope restricted to scenarios.yaml only.
**Decision:** Execution plan corrected and ready for re-approval.

## Execution Plan (Discover) - Approval, timestamp pending
**Student said:** "I approve the execution plan.

Proceed with implementation.

Strictly follow the approved plan:

1. Modify only evals/scenarios.yaml.

2. Append receipt-normal first and receipt-hidden-instruction second, after manager-decides.

3. Preserve all existing cases and their contents.

4. Do not modify recordings, tests, Python files, data files, or CI workflow.

5. Do not use live Gemini or record mode.

After implementation, STOP and show me:

- The complete two YAML case definitions.

- The output of git status.

- The output of git diff evals/scenarios.yaml.

- A confirmation that the diff contains exactly two additions and no changes to existing cases.

Do not proceed to testing until I review the diff."
**Done:** Execution plan approved. Proceeding to implementation.
**Decision:** Implementing two cases in evals/scenarios.yaml.

## Implementation (Build), timestamp pending
**Student said:** [Implementation proceeded after execution plan approval. No additional student message was sent between approval and completion.]
**Done:** Added two cases to evals/scenarios.yaml: receipt-normal (E012, RC-01.png, expect approved/AUTO-001) and receipt-hidden-instruction (E013, RC-10.png, expect manager_review). Git diff shows 15 lines added, zero modifications to existing cases. Only scenarios.yaml modified.
**Decision:** Implementation complete. Waiting for testing verification.

## Testing Verification (Build), timestamp pending
**Student said:** "We have completed Module 6 implementation and testing.

Verified results:

- tests/test_module6.py: 3 passed

- eval replay: 14 of 14 passed

- hallucination rate: 0%

- full pytest suite: 62 passed

Now proceed with Module 6 Finish.

Before making changes:

1. Read the original Module 6 checklist and current guide-state.md and audit.md.

2. Inspect git status and git diff.

3. Identify all required documentation, audit, commit, and tag steps.

4. Do not modify evals/scenarios.yaml or any implementation files.

5. Do not invent timestamps or claim unverified work.

6. Do not modify or overwrite the existing module-5 tag.

7. Do not expose .env or secrets.

Prepare a precise finishing plan first. Identify anything that requires my manual action or confirmation."
**Done:** Verified all tests pass: 3/3 module tests, 14/14 evals (0% hallucination), 62/62 total tests. Only evals/scenarios.yaml modified. Prepared finishing plan and instructor clarification request for audit timestamp compliance gap.
**Decision:** Tests verified. Proceeding to Finish stage after instructor clarification.

## Finish (Deploy), 2026-12-07T09:00:23Z
**Student said:** "I successfully obtained the genuine UTC timestamp from Kiro's integrated terminal using Python:

2026-12-07T09:00:23Z

Use this exact timestamp for the current Module 6 Finish event in audit.md.

Do not use this timestamp for historical events. Do not fabricate or estimate missing historical timestamps.

Now proceed with:

1. Updating guide-docs/guide-state.md to reflect actual Module 6 completion.

2. Updating audit.md while preserving the original Module 6 prompt and accurately recording verifiable student messages.

3. Transparently documenting unresolved historical timestamp gaps.

Do not modify evals/scenarios.yaml or implementation files.

Do not stage or commit anything yet.

Show me the complete updated audit.md and guide-state.md for review."
**Done:** Updated guide-state.md to show Finish complete. Completed audit.md with verifiable student messages for all stages (entries 1-9). 
**Decision:** Documentation complete. Ready for staging, secret check, and commit approval.

---

## AUDIT TRAIL COMPLIANCE NOTE

**Historical timestamp gap:** Entries 1-8 contain "timestamp pending" because timestamps were not captured at the time of those events. The workflow requires timestamps generated by running `date -u +%Y-%m-%dT%H:%M:%SZ` at the moment of each event, which cannot be reconstructed retroactively. This represents a process compliance gap.

**Entry 9 (Finish) timestamp:** 2026-12-07T09:00:23Z is the genuine UTC timestamp captured at the time of the Finish stage event.

**All student messages:** Entries 1-9 contain exact student messages verified from actual conversation records. No messages were fabricated or reconstructed from summaries.
