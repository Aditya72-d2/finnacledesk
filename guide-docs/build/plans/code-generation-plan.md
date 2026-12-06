# Module 3a: Code Generation Plan

## Implementation Steps

### Step 1: Add required imports to server.py
- [x] Add `import csv` at the top with other imports
- [x] Add `from pathlib import Path` at the top
- [x] Verify json is already imported (it is)

**Explanation:** We need csv.DictReader to parse the CSV file, and Path to construct the file path relative to the project root.

---

### Step 2: Define the tool function with decorator
- [x] Add `@mcp.tool()` decorator
- [x] Define function signature: `def get_my_expense_claims(ctx: Context) -> str:`
- [x] Add docstring describing what the tool returns

**Explanation:** The @mcp.tool() decorator registers this function as an MCP tool. The only parameter is ctx: Context - no other parameters means no inputs the model can supply. The return type is str (JSON).

---

### Step 3: Read and validate the asker
- [x] Use `asker = getattr(ctx.request_context.meta, "asker_id", None)`
- [x] Add guard: `if not asker: raise ValueError("Missing asker: this tool needs to know who is asking")`
- [x] Add logging: `logger.info("get_my_expense_claims called by %s", asker)`

**Explanation:** The asker comes from the system's metadata, never from the model. If it's missing, we fail with a clear error. Logging helps debugging but goes to stderr to protect the MCP protocol.

---

### Step 4: Load the CSV file
- [x] Build path: `claims_file = Path(__file__).parent.parent / "data" / "expense_claims.csv"`
- [x] Open and read with csv.DictReader
- [x] Convert to list: `all_claims = list(csv.DictReader(f))`

**Explanation:** __file__ is server.py in finnacle_mcp_server/, so parent.parent gets us to the project root, then /data/expense_claims.csv. DictReader gives us dicts with field names as keys.

---

### Step 5: Filter claims by employee_id
- [x] Filter: `my_claims = [claim for claim in all_claims if claim["employee_id"] == asker]`

**Explanation:** Only keep rows where the employee_id column matches the asker. If asker is "E999" (not in data), the list will be empty, which is correct.

---

### Step 6: Sort by expense_date descending
- [x] Sort: `my_claims.sort(key=lambda c: c["expense_date"], reverse=True)`

**Explanation:** reverse=True gives descending order. The dates are YYYY-MM-DD strings, which sort correctly lexicographically (2026-12-02 > 2026-11-20).

---

### Step 7: Convert amounts to integers
- [x] For each claim in my_claims: `claim["amount"] = int(claim["amount"])`

**Explanation:** The CSV has amounts as strings "650", "1840", etc. Convert to integers 650, 1840 for JSON output. Do this after filtering to only process the claims we're returning.

---

### Step 8: Return as JSON
- [x] Return: `return json.dumps(my_claims, ensure_ascii=False)`

**Explanation:** json.dumps converts the list of dicts to a JSON string. ensure_ascii=False allows non-ASCII characters (like rupee symbols if they appear in vendor names).

---

### Step 9: Run pytest tests
- [x] Run `uv run pytest tests/test_module3a.py -v`
- [x] Verify all 7 tests pass
- [x] Check the summary line

**Explanation:** The tests validate the tool exists, returns correct data, has no inputs, fails properly when asker is missing, and handles edge cases.

---

### Step 10: Test with tools_check.py
- [x] Run `uv run tools_check.py --as E017`
- [x] Verify output shows only EXP-0033
- [x] Run `uv run tools_check.py --as E012`
- [x] Verify output shows EXP-0031 first, then EXP-0027

**Explanation:** This tests the tool through the MCP protocol as the desk will call it. Verifies filtering and sorting work correctly.

---

### Step 11: Run the full system check
- [x] Run `uv run check.py`
- [x] Verify every check shows "PASS"

**Explanation:** Ensures the broader system still works with the new tool added.

---

### Step 12: Review and document
- [x] Review the tool code for clarity
- [x] Ensure no debug prints or temporary code remains
- [x] Update audit.md with completion entry
- [x] Update guide-state.md to reflect Code and Test Run completion

**Explanation:** Final cleanup ensures production-ready code and complete documentation.

---

## Code Style Notes

- **Imports:** Keep stdlib imports grouped, then third-party
- **Type hints:** Use Python 3.12+ style (no List from typing needed)
- **Variable names:** Use clear names like `asker`, `my_claims`, `claims_file`
- **Error messages:** Be specific ("Missing asker...") not generic
- **Comments:** Brief comments for the CSV reading and sorting logic
- **Formatting:** Follow existing code style (4-space indent, blank lines)

---

## Docstring Template

The tool's docstring should be clear for the AI model:

```
"""Get my expense claims.

Returns a list of the asker's expense claims, newest first by expense date.
Takes no input. Each claim has these fields:
- claim_id (string, e.g., "EXP-0031")
- employee_id (string)
- expense_date (string, YYYY-MM-DD format)
- vendor (string)
- category (string, e.g., "meal", "local_conveyance")
- amount (integer, in rupees)
- status (string, e.g., "approved", "pending")
- decided_by (string, rule ID or empty)
- submitted_on (string, YYYY-MM-DD format)
"""
```

---

## Security Checklist

Before marking complete, verify:

- [ ] Function signature has only `ctx: Context` parameter
- [ ] No other parameters, no Annotated types
- [ ] Asker read with `getattr(ctx.request_context.meta, "asker_id", None)`
- [ ] ValueError raised if asker is None
- [ ] Error message contains the word "asker"
- [ ] Filter by employee_id == asker
- [ ] Sort by expense_date descending
- [ ] All 9 CSV fields returned
- [ ] Logging goes to stderr (logger.info), not stdout
- [ ] No print() statements

---

## Explanation for Student

**Why zero inputs?** When we give the AI model a tool, it decides what arguments to pass. If we had an `employee_id` parameter, a user might say "Show me Rohan's expenses" and the model would call `get_my_expense_claims(employee_id="E012")`. That's a data leak! By accepting zero inputs, we remove this attack surface. The desk tells the tool who is asking through a secure channel (_meta) that the model never sees.

**Why read the CSV every call?** For Module 3a, the data is small (6 claims) and rarely changes, so we keep it simple: read the file fresh each time. In production, you'd use a database with caching. But this teaches the security pattern first, before optimization.

**Why sort by expense_date?** An employee wants to see their recent expenses first - when they spent money, not when they filed the paperwork. If they had lunch yesterday (expense_date=yesterday) but submit the claim today (submitted_on=today), they care about yesterday's date.

**The CSV → dict → JSON flow:** csv.DictReader reads each row as a dict like `{"claim_id": "EXP-0031", "amount": "1840", ...}`. We filter the list, sort it, convert amount strings to integers, and json.dumps turns it into a JSON string that MCP sends back to the desk.

**Testing strategy:** Unit tests with pytest verify the logic (filtering, sorting, error handling). Integration tests with tools_check.py verify it works through the MCP protocol. This two-layer approach catches both code bugs and integration issues.
