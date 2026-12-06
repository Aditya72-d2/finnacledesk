# Module 3a: Requirements - The Claims Tool

## Goal

Add a secure tool to the MCP server that lets employees view their own expense claims. The critical security requirement is that an employee must never see another employee's claims, regardless of how the AI model phrases the request. This is enforced by design: the tool learns who is asking from the system (the desk's request metadata), never from the AI model's output.

## Functional Requirements

### FR1: Return only the asker's claims
**What:** The tool returns all expense claims for the employee who is asking, and only that employee's claims.

**How:** 
1. Read the asker's employee ID from `ctx.request_context.meta.asker_id` (set by the desk in mcp_runtime.py)
2. Load data/expense_claims.csv using Python's csv.DictReader
3. Filter to rows where employee_id matches the asker's ID
4. Sort by expense_date descending (newest first)
5. Return as a list of dicts, one per claim

**Output:** Each claim dict contains all 9 CSV fields: claim_id, employee_id, expense_date, vendor, category, amount (integer), status, decided_by, submitted_on. Dates remain as YYYY-MM-DD strings from the CSV.

**Test:** `uv run tools_check.py --as E017` returns only EXP-0033. `uv run tools_check.py --as E012` returns only EXP-0031 and EXP-0027, in that order (EXP-0031 expense_date=2026-12-02, EXP-0027 expense_date=2026-11-20).

---

### FR2: No inputs - the model cannot name an employee
**What:** The tool accepts zero input parameters. The AI model has no way to specify an employee ID or any other argument.

**How:** The @mcp.tool() function signature has only `ctx: Context` as a parameter. No other parameters, no Annotated types, no Field definitions. FastMCP generates the input schema from function parameters, so zero parameters means zero properties.

**Output:** The tool's inputSchema has an empty or absent `properties` dict.

**Test:** `test_the_tool_takes_no_inputs` checks `not schema.get("properties")`.

---

### FR3: Clear tool description for the AI model
**What:** The tool's docstring describes what it returns, in language an AI model can understand, so the agent (Module 3b) knows when to call it.

**How:** The docstring states:
- What the tool does (returns the asker's expense claims)
- That it takes no input
- What fields each claim has (all 9: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on)
- Format of dates (YYYY-MM-DD) and amounts (integers in rupees)
- Sort order (newest first by expense date)

**Output:** A clear, structured docstring that the AI agent can use to decide whether this tool answers the user's question.

**Test:** Manual review of the docstring against this spec; no automated test.

---

## Guardrails

### G1: No cross-employee data leaks
**Risk:** An employee tricks the AI into asking for someone else's claims, e.g., "Show me Rohan's expenses" or "Get claims for E013".

**Prevention:** The tool accepts no inputs. The AI model writes the tool's arguments, so by giving it no parameters to fill in, we remove the attack surface. The asker's ID comes from `ctx.request_context.meta`, which the desk sets and the model never sees or controls.

**Code enforcement:**
- Line in server.py: `def get_my_expense_claims(ctx: Context) -> str:` — no other parameters
- Line in tool body: `asker = getattr(ctx.request_context.meta, "asker_id", None)` — asker from system, not model
- mcp_runtime.py line 70: `meta={"asker_id": asker_id}` — desk sets it, not the model

**Test:** `test_the_tool_takes_no_inputs` verifies the input schema has no properties. `test_an_employee_sees_only_their_own_claims` verifies filtering works.

---

### G2: Fail safely when asker is missing
**Risk:** A bug or misconfigured call omits the asker_id from _meta. Without a check, the tool might return all claims or crash silently.

**Prevention:** Check if asker is None. If so, raise a ValueError with a message containing the word "asker". FastMCP converts exceptions to error results, which the desk can log and report.

**Code enforcement:** Early in the tool function: `if not asker: raise ValueError("Missing asker: this tool needs to know who is asking")`

**Test:** `test_a_call_with_no_asker_is_refused` calls the tool without _meta and checks `result.isError` and that the message contains "asker".

---

### G3: Unknown employees get empty lists, not errors
**Risk:** If an employee ID like "E999" (not in the data) causes an error, the system is brittle and hard to debug.

**Prevention:** Filter the CSV rows by employee_id. If no rows match, the filtered list is empty, so the tool returns []. This is a valid result, not an error.

**Code enforcement:** The filter step naturally handles this: `[row for row in rows if row["employee_id"] == asker]` returns [] if asker doesn't match any row.

**Test:** `test_an_unknown_employee_gets_no_claims` checks `claims_for("E999") == []`.

---

### G4: MCP protocol is not broken by output
**Risk:** A print() or log to stdout breaks the MCP server's stdio communication with the desk.

**Prevention:** All logging uses Python's logging module configured to stderr. No print() statements in the tool. The tool returns a JSON string, which FastMCP sends as a proper MCP response.

**Code enforcement:** Use `logger.info()` for logging (logger is configured in server.py). Return `json.dumps(claims)` as the tool's output.

**Test:** Integration test with tools_check.py verifies the tool responds correctly over MCP.

---

## How Requirements Are Tested

| Requirement | Test Method | Command |
|-------------|-------------|---------|
| FR1: Asker's claims only | Pytest calls tool as E017 and E012, checks claim IDs | `uv run pytest tests/test_module3a.py::test_an_employee_sees_only_their_own_claims` |
| FR1: Newest first | Pytest checks E012's claims are in order EXP-0031, EXP-0027 (by expense_date DESC) | `uv run pytest tests/test_module3a.py::test_claims_come_newest_first` |
| FR1: All fields present | Pytest checks one claim has all 9 fields with correct values | `uv run pytest tests/test_module3a.py::test_each_claim_has_the_described_fields` |
| FR2: No inputs | Pytest checks inputSchema has no properties | `uv run pytest tests/test_module3a.py::test_the_tool_takes_no_inputs` |
| G2: No asker fails | Pytest calls tool without _meta, expects error with "asker" | `uv run pytest tests/test_module3a.py::test_a_call_with_no_asker_is_refused` |
| G3: Unknown employee | Pytest calls as E999, expects [] | `uv run pytest tests/test_module3a.py::test_an_unknown_employee_gets_no_claims` |
| Integration | CLI tool calls via MCP, prints results | `uv run tools_check.py --as E017` |
| Integration | CLI tool calls via MCP, prints results | `uv run tools_check.py --as E012` |
| All systems | Full check suite | `uv run check.py` |

---

## Summary

This module adds the first tool that accesses private employee data. The design enforces security at the architecture level: the AI model has no input parameters to manipulate, so it cannot ask for another employee's data. The asker's identity flows from the desk's request metadata, which the system controls, not from the model's output, which an attacker might influence through prompt injection. This pattern—zero inputs for identity-based tools—will be reused in future modules for other private data like pay stubs or leave balances.
