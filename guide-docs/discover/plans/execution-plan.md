# Module 2: Execution Plan

## Overview

Implement three functions to enable retrieval-augmented generation over the Finance handbook. No changes to existing infrastructure, UI, or handler logic—only fill in the placeholder functions.

## Files to Change

### 1. `build_index.py` - Function: `split_into_rules(text)`
**Current state:** Raises `NotImplementedError`

**What to add:**
- Use the given `RULE_ID_PATTERN` regex to find all rule headings in the handbook
- Extract rule_id (group 1) and title (group 2) from each match
- Slice the text between consecutive headings to get each rule's content
- For the last rule, slice from its heading to end-of-file
- Trim whitespace from each rule's text
- Build the `full_content` string as `f"{rule_id} {title}\n\n{text}"`
- Return a list of dicts with keys: `rule_id`, `title`, `text`, `full_content`

**Why here:** This function is called during index building. The handbook structure is already cleaned by `clean_markdown()`, so we work with consistent heading format.

**Test coverage:** `test_the_handbook_splits_into_its_12_rules` and `test_each_rule_has_its_id_title_and_text`

---

### 2. `handbook_search.py` - Function: `search(question)`
**Current state:** Raises `NotImplementedError`

**What to add:**
- Call `embed_question(question)` to get the question's embedding vector
- Call `open_collection()` to get the ChromaDB collection
- Call `collection.query()` with the embedding, requesting `n_results=TOP_K`, including metadata and documents
- Extract parallel lists: ids, distances, metadatas from the query result
- For each result, build a passage dict with:
  - `rule_id`, `title`, `text`, `source` from metadata
  - `score` = `max(0, min(1, 1 - distance))` to clamp to [0, 1]
- Return the list of passages (already in best-first order from Chroma)

**Why here:** Separates search logic from handler. The MCP server in Module 3 will use this same function.

**Test coverage:** `test_the_closest_rule_comes_first` and `test_passages_are_best_first_with_all_their_fields`

**Chroma API note:** The query returns a dict like:
```python
{
    'ids': [['FIN-003', 'FIN-001', ...]],
    'distances': [[0.02, 0.15, ...]],
    'metadatas': [[{...}, {...}, ...]],
    'documents': [['text1', 'text2', ...]]
}
```
We need the first element of each list (Chroma wraps results in an extra list layer).

---

### 3. `handbook_search.py` - Function: `found_rule_ids(reply, passages)`
**Current state:** Raises `NotImplementedError`

**What to add:**
- Build a set of rule IDs from passages for fast lookup: `found = {p["rule_id"] for p in passages}`
- Use the given `RULE_ID` regex to find all rule ID matches in the reply
- Iterate through matches in order, keeping only IDs in the `found` set
- Track seen IDs to avoid duplicates (use a set or list checking)
- Return the list of unique IDs in the order they first appear in the reply

**Why here:** Plain Python string processing, no AI or database calls needed. Handler calls this to filter citations.

**Test coverage:** `test_only_rule_ids_the_search_found_are_kept` and `test_a_made_up_rule_is_never_shown_as_a_source`

**Example:**
```python
reply = "Per FIN-099 and FIN-001, meals are covered (FIN-001)."
passages = [{"rule_id": "FIN-001"}, {"rule_id": "FIN-003"}]
# Returns: ["FIN-001"]  (FIN-099 filtered out, FIN-001 kept once)
```

---

## Files That Do NOT Change

- ✅ `handler.py` - Already calls `search()` and `found_rule_ids()` correctly
- ✅ `build_index.py` - Only `split_into_rules()` changes; download, embedding, and storing stay as-is
- ✅ `handbook_search.py` - Only the two functions above; `open_collection()` and `embed_question()` are given
- ✅ `tests/test_module2.py` - Locked; don't modify
- ✅ `main.py`, `ui/`, `gemini_client.py`, `check.py`, `ask.py` - No changes needed
- ✅ `pyproject.toml` - chromadb pinned at 1.5.9, no dependency changes

---

## Tests to Write

**None required.** The locked test file `tests/test_module2.py` provides complete coverage:
- Splitting: 2 tests
- Searching: 2 tests  
- Filtering: 2 tests
- Live test (skipped unless RUN_LIVE=1): 1 test

If I want to add exploratory tests during development, I'll create `tests/test_module2_extra.py` and delete it before commit.

---

## What We Will NOT Do

This module's scope is limited to the three functions:

- ❌ Not changing the handbook format or adding new rules
- ❌ Not modifying the embedding model or task types (RETRIEVAL_DOCUMENT/QUERY are set)
- ❌ Not adjusting TOP_K or the confidence thresholds (0.7 for "verified")
- ❌ Not changing how handler builds the prompt or processes citations
- ❌ Not adding new endpoints or UI features
- ❌ Not creating the MCP server (that's Module 3)

---

## Implementation Order

1. **`split_into_rules()`** - Parse the handbook
   - Start here because we can test it immediately without Gemini or Chroma
   - Run the split tests to verify before moving on

2. **`search()`** - Query the index
   - Needs `split_into_rules()` working so we can build the index
   - The fake_index fixture in tests lets us verify logic without real embeddings

3. **`found_rule_ids()`** - Filter rule IDs
   - Pure Python, independent of the other functions
   - Can develop and test in parallel with search

4. **Integration testing**
   - Build the real index: `uv run build_index.py`
   - Test with CLI: `uv run ask.py "What is my meal limit?" --as E012`
   - Run full checks: `uv run check.py`

---

## Success Criteria Verification

After implementation, verify each criterion:

1. ✅ `uv run pytest tests/test_module2.py` - All pass, live test skipped
2. ✅ `uv run build_index.py` - Ends with "Rules indexed: 12"
3. ✅ `uv run ask.py "What is my meal limit?" --as E012` - Cites FIN-001 only
4. ✅ `uv run ask.py "What does rule FIN-099 say?" --as E012` - No citation for FIN-099
5. ✅ `uv run check.py` - Every line PASS

---

## Estimated Scope

- **Lines of code:** ~40 total (15 for split, 20 for search, 5 for filter)
- **Time:** One implementation cycle (functions are straightforward)
- **Risk:** Low - well-defined interfaces, comprehensive tests, no API changes
