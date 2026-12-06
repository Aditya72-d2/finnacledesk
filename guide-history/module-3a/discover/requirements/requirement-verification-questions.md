# Module 3a: Requirement Verification Questions

## Question 1: Error handling when asker is missing
When a tool call has no asker_id in the request's _meta, should the tool:

**Options:**
A) Raise a ValueError with a message like "Missing asker: this tool needs to know who is asking"
B) Return an empty list []
C) Log a warning and return an error message string
D) Other (please describe)

**Recommended:** A - The test expects `result.isError` to be true and the message to contain "asker". Raising an exception makes the MCP framework mark the result as an error.

**Reasoning:** From test: `assert result.isError` and `assert "asker" in message.lower()`. The pattern in MCP tools is to raise exceptions, which FastMCP converts to error results.

[Answer]: A

---

## Question 2: Sorting claims
The requirement says "newest first". Should we sort by:

**Options:**
A) expense_date (when the expense happened)
B) submitted_on (when the claim was submitted)
C) claim_id (they're sequential, like EXP-0033)
D) Other (please describe)

**Recommended:** A - The official Module 3a student guide requires sorting by expense_date descending. The test checks the order is `["EXP-0031", "EXP-0027"]` for E012. Looking at the data, EXP-0031 has expense_date=2026-12-02, EXP-0027 has expense_date=2026-11-20, so sorting by expense_date DESC gives EXP-0031 first (Dec 2 is newer than Nov 20).

**Reasoning:** The test verifies specific claim_id order. Checking the CSV, sorting by expense_date DESC matches the expected order.

[Answer]: A

---

## Question 3: Return format for dates
The description says "dates as YYYY-MM-DD". Should we:

**Options:**
A) Keep dates as strings exactly as they appear in the CSV (they're already YYYY-MM-DD)
B) Parse to datetime objects and format them
C) Convert to a different format for the AI
D) Other (please describe)

**Recommended:** A - The CSV already has dates in YYYY-MM-DD format, and the test checks `claim["expense_date"] == "2026-12-07"` as a string. No conversion needed.

**Reasoning:** The test expects string comparison. The CSV format matches the required format, so just pass through.

[Answer]: A

---

## Question 4: Amount field format
The description says "amounts in rupees". Should we:

**Options:**
A) Return amounts as integers (650, 900, 1840) from the CSV
B) Return as floats with 2 decimal places (650.00)
C) Return as strings with currency symbol ("₹650")
D) Other (please describe)

**Recommended:** A - The CSV has integer values, and there's no test validating decimal places or symbols. Keep them as integers for simplicity.

**Reasoning:** No test requires specific formatting, and the CSV data is already clean integers. The AI model can understand "650" means ₹650 when the description says "amounts in rupees".

[Answer]: A

---

## Question 5: Empty Pydantic model for no inputs
To ensure the tool accepts no inputs, should we:

**Options:**
A) Create a Pydantic model with no fields (class GetMyExpenseClaimsInput(BaseModel): pass)
B) Use None as the input schema
C) Not annotate any parameters beyond ctx: Context
D) Other (please describe)

**Recommended:** C - Looking at search_handbook, it has an annotated parameter `question: Annotated[str, Field(...)]`. For no inputs, we simply don't add any parameters beyond `ctx: Context`. The test checks `not schema.get("properties")`, meaning the properties dict should be empty.

**Reasoning:** FastMCP generates the input schema from function parameters. No parameters = no properties = no way for the model to provide input.

[Answer]: C

---

## Question 6: Reading CSV data
How should we read and filter expense_claims.csv:

**Options:**
A) Use Python's csv.DictReader to read all rows, filter by employee_id, sort, and return as list of dicts
B) Use pandas for more robust CSV handling
C) Read the file as text and parse manually
D) Other (please describe)

**Recommended:** A - The project uses stdlib for data/employees.csv (see ask.py). No pandas dependency exists. csv.DictReader is straightforward and matches existing patterns.

**Reasoning:** Keep dependencies minimal, follow existing project patterns, and csv.DictReader gives us dicts directly which we can filter and return as JSON.

[Answer]: A

---

## Assumptions

Based on the code review and requirements, I'm making these assumptions:

1. **The CSV file exists and is well-formed**: data/expense_claims.csv has consistent structure with the 9 fields shown in the sample.

2. **Employee IDs are unique and valid**: An employee_id in _meta matches the employee_id column in the CSV exactly.

3. **Unknown employees get empty lists**: If someone asks with employee_id "E999" (not in the data), return [], not an error. The test verifies this: `assert claims_for("E999") == []`.

4. **All CSV fields are returned**: The tool returns every field from the CSV row unchanged (claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on).

5. **The tool description is for the AI model**: Since Module 3b will build the agent that decides when to call this tool, the description must be clear enough for an LLM to understand what the tool does and when to use it.

6. **Standard error for logging**: The MCP server communicates over stdio, so any logging must go to stderr to avoid breaking the protocol.

7. **Sorting by expense_date**: The official Module 3a guide requires sorting by expense_date descending (newest first), not submitted_on.

All answers confirmed as recommended options.
