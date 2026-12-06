# Module 3a: Execution Plan

## Overview

Add one tool function to the existing MCP server in `finnacle_mcp_server/server.py`. The tool reads expense claims from CSV, filters them to the asking employee only, sorts by expense date, and returns them as JSON. No changes to any other files.

## Files to Change

### 1. `finnacle_mcp_server/server.py` - Add `get_my_expense_claims` tool
**Current state:** Has `search_handbook` tool; a comment marks where to add the new tool (line 44: "# Module 3a: add the get_my_expense_claims tool below this line.")

**What to add:**
- Import csv and Path at the top
- Define the tool function with @mcp.tool() decorator
- Read asker from `ctx.request_context.meta.asker_id`
- Raise ValueError if asker is None
- Load data/expense_claims.csv with csv.DictReader
- Filter rows where employee_id matches asker
- Sort filtered claims by expense_date descending
- Convert to JSON and return

**Why here:** This is the MCP server file where tools are defined. The search_handbook tool above it shows the pattern to follow.

**Function signature:** `def get_my_expense_claims(ctx: Context) -> str:` - only ctx parameter, no other inputs

**Test coverage:** All 7 tests in test_module3a.py verify this function

---

## Files That Do NOT Change

- ✅ `mcp_runtime.py` - Already passes asker_id in _meta correctly
- ✅ `tests/test_module3a.py` - Locked test file
- ✅ `handler.py`, `main.py`, `gemini_client.py` - No integration yet (Module 3b)
- ✅ `data/expense_claims.csv`, `data/employees.csv` - Read-only data
- ✅ `pyproject.toml` - Dependencies already set (mcp==1.30.0)
- ✅ All other server infrastructure files

---

## Tests to Write

**None required.** The locked test file `tests/test_module3a.py` provides complete coverage:
- Tool exists
- Returns only asker's claims
- Claims sorted newest first (by expense_date)
- All 9 fields present with correct format
- Tool takes no inputs
- Call without asker fails properly
- Unknown employee gets empty list

If I want to add exploratory tests during development, I'll create `tests/test_module3a_extra.py` and delete it before commit.

---

## What We Will NOT Do

This module's scope is limited to the tool itself:

- ❌ Not integrating the tool with the agent (that's Module 3b)
- ❌ Not calling the tool from handler.py yet
- ❌ Not exposing the tool through the chat UI
- ❌ Not adding pagination or filtering (the tool returns all claims for the asker)
- ❌ Not validating or processing claims (just returning raw CSV data)
- ❌ Not adding any other tools (just get_my_expense_claims)
- ❌ Not changing the CSV data or adding new fields

---

## Implementation Order

1. **Add imports** - csv module and Path from pathlib at the top of server.py
   - Needed to read the CSV file

2. **Define the tool function** - Add @mcp.tool() decorator and function signature
   - Start with the structure following search_handbook pattern

3. **Read the asker** - Get asker_id from ctx.request_context.meta
   - Guard clause: raise ValueError if None

4. **Load and filter CSV** - Read expense_claims.csv, filter by employee_id
   - Use csv.DictReader for clean dict output

5. **Sort claims** - Sort by expense_date descending
   - Most recent expense dates first

6. **Return JSON** - Convert list of dicts to JSON string
   - Use json.dumps with ensure_ascii=False like search_handbook

7. **Add logging** - Log the call with asker_id to stderr
   - Follow the pattern: `logger.info("get_my_expense_claims called by %s", asker)`

8. **Test with pytest** - Run the full test suite
   - All 7 tests must pass

9. **Test with tools_check.py** - Verify via MCP as the desk will call it
   - Check E017 gets only EXP-0033
   - Check E012 gets EXP-0031 then EXP-0027

---

## Success Criteria Verification

After implementation, verify each criterion:

1. ✅ `uv run pytest tests/test_module3a.py` - All pass
2. ✅ `uv run tools_check.py --as E017` - Lists EXP-0033 only
3. ✅ `uv run tools_check.py --as E012` - Lists EXP-0031, EXP-0027 in that order
4. ✅ `uv run check.py` - Every line PASS

---

## Security Design Verification

The implementation enforces security by design:

| Security Requirement | How the Code Enforces It | Where to Verify |
|---------------------|---------------------------|-----------------|
| No cross-employee access | Zero input parameters; asker from _meta only | Function signature has only ctx: Context |
| AI can't name an employee | No Annotated parameters, no Field definitions | Test: schema has no properties |
| Asker comes from system | `getattr(ctx.request_context.meta, "asker_id", None)` | Line in function body |
| Missing asker fails safely | `if not asker: raise ValueError("Missing asker...")` | Test: call without _meta fails |
| Unknown employee safe | Filter returns [] if no match | Test: E999 returns [] |
| No protocol break | logger to stderr, return JSON string | Integration test with tools_check.py |

---

## Estimated Scope

- **Lines of code:** ~25 for the tool function
- **Time:** One implementation cycle (straightforward CSV filtering)
- **Risk:** Low - well-defined interface, pattern to follow, comprehensive tests
- **Dependencies:** None added (csv and pathlib are stdlib, json already imported)

---

## CSV Data Understanding

For reference, the claims we're working with:

**E012 (Rohan Gupta):**
- EXP-0031: expense_date=2026-12-02, submitted_on=2026-12-02, amount=1840 (Cafe Aroma, meal)
- EXP-0027: expense_date=2026-11-20, submitted_on=2026-11-21, amount=420 (Chai Point, meal)

**E017 (Karan Bose):**
- EXP-0033: expense_date=2026-12-07, submitted_on=2026-12-08, amount=4200 (The Bay Leaf, client_entertainment, pending)

**E013, E014, E016:** Each has one claim
**E999 (test case):** No claims in data

Sorting by expense_date DESC ensures E012 sees EXP-0031 before EXP-0027 (Dec 2 > Nov 20).
