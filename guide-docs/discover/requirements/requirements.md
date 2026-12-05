# Module 2: Requirements - RAG over the Handbook

## Goal

Enable FinnacleDesk to answer Finance policy questions using the company handbook as the source of truth, not Gemini's training data. Every answer must be verifiable: the desk shows only the handbook rules that the search actually found, never rule IDs that Gemini invents.

## Functional Requirements

### FR1: Parse handbook into searchable rules
**What:** Split the Finance handbook into 12 separate rule passages, one per rule.

**How:** Each rule starts with a heading matching the pattern `### **[RULE_ID] [Title]**` (e.g., `### **FIN-001 Meals**`). The rule's text includes everything from the end of that heading line to the start of the next rule's heading (or end of file for the last rule), with leading and trailing whitespace trimmed.

**Output:** Each rule is a dictionary with:
- `rule_id`: The rule identifier (e.g., "FIN-001")
- `title`: The rule title (e.g., "Meals")
- `text`: The rule's content, without its heading
- `full_content`: The embedded text, formatted as `"{rule_id} {title}\n\n{text}"`

**Test:** `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules` and `test_each_rule_has_its_id_title_and_text` pass. FIN-001's text contains "2,500" but not "FIN-003".

---

### FR2: Search by semantic similarity
**What:** Given a question, return the 5 most relevant handbook passages, ranked by how closely they match the question's meaning.

**How:** 
1. Convert the question to a vector using Gemini embeddings (task type: RETRIEVAL_QUERY)
2. Query the ChromaDB collection (which stores passages with task type RETRIEVAL_DOCUMENT)
3. Use cosine similarity to measure closeness
4. Return the top 5 matches with metadata and scores

**Output:** Each passage includes `rule_id`, `title`, `text`, `source` (from metadata), and `score` (1 minus cosine distance, clamped to [0, 1]).

**Test:** `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first` passes. The passage with the smallest cosine distance to the question appears first with a score near 1.0.

---

### FR3: Filter out hallucinated rule IDs
**What:** From Gemini's reply, extract only the rule IDs that the search actually found. Any rule ID that wasn't in the search results (like a made-up "FIN-099") must be excluded from the sources list.

**How:**
1. Use regex `\b[A-Z]+-\d{3}\b` to find all rule ID mentions in the reply
2. Keep only IDs that appear in the passages list
3. Return them in the order they first appear in the reply (no duplicates)

**Output:** A list of rule IDs, e.g., `["FIN-001", "FIN-003"]`.

**Test:** `uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept` and `test_a_made_up_rule_is_never_shown_as_a_source` pass. When the reply mentions FIN-099 and FIN-001, but only FIN-001 was found by search, the sources show only FIN-001.

---

## Guardrails

### G1: No hallucinated sources
**Risk:** Gemini might cite rules that don't exist or weren't found by the search. If FIN-099 appears as a source, finance staff waste time looking for a non-existent rule.

**Prevention:** The `found_rule_ids()` function acts as a filter. It cross-checks every rule ID in Gemini's reply against the search results. Only IDs that appear in the passages list are returned. This check happens in `handler.py` before building the citations.

**Code enforcement:** Line 108 in `handler.py`: `cited_ids = handbook_search.found_rule_ids(reply, passages) if passages else []`. Line 113: `cited = sorted((p for p in passages if p["rule_id"] in cited_ids), ...)`. A made-up ID fails the membership test and never reaches the citations list.

**Test:** Success criterion #4 verifies this: asking about FIN-099 produces zero citations.

---

### G2: Scores stay in valid range
**Risk:** If Chroma returns unexpected distance values (negative or >1), score calculations could produce meaningless numbers that break confidence thresholds.

**Prevention:** The score is clamped to [0, 1] using `max(0, min(1, 1 - distance))`.

**Code enforcement:** Computed in `search()` before returning passages.

**Test:** `test_passages_are_best_first_with_all_their_fields` asserts `all(0.0 <= s <= 1.0 for s in scores)`.

---

### G3: Rule text boundaries are correct
**Risk:** If a rule's text includes the next rule's heading, passages will contain wrong information. If text is cut off too early, passages will be incomplete.

**Prevention:** Use regex to find all rule headings first, then slice text between consecutive heading positions. The last rule extends to end-of-file.

**Code enforcement:** In `split_into_rules()`, after finding all heading matches, loop through pairs of positions to extract text for each rule.

**Test:** `test_each_rule_has_its_id_title_and_text` checks that FIN-001's text includes its own content ("2,500") but not the next rule's ID ("FIN-003").

---

## How Requirements Are Tested

| Requirement | Test Method | Command |
|-------------|-------------|---------|
| FR1: Parse rules | Pytest checks rule count, structure, and boundaries | `uv run pytest tests/test_module2.py -k split` |
| FR2: Search | Pytest uses fake embedder to verify ranking and scores | `uv run pytest tests/test_module2.py -k search` |
| FR3: Filter IDs | Pytest mocks handler with known passages and reply | `uv run pytest tests/test_module2.py -k hallucinated` |
| G1: No hallucinations | CLI test with FIN-099 question shows no citations | `uv run ask.py "What does rule FIN-099 say?" --as E012` |
| G2: Valid scores | Pytest assertion on score range | `uv run pytest tests/test_module2.py -k passages_are_best` |
| G3: Boundaries | Pytest checks FIN-001 content | `uv run pytest tests/test_module2.py -k id_title_and_text` |
| Integration | Build index, check rule count | `uv run build_index.py` (output: "Rules indexed: 12") |
| Integration | Ask real question, verify citation | `uv run ask.py "What is my meal limit?" --as E012` |
| All systems | Full check suite | `uv run check.py` |

---

## Summary

This module adds retrieval-augmented generation (RAG) to FinnacleDesk. Instead of relying on Gemini's memory, the desk searches a vector index of the handbook, finds the most relevant rules, and shows them to Gemini as context. The key safety feature is filtering: only rule IDs that the search found can appear as sources, so finance staff never see made-up references. The result is verifiable, source-backed answers to policy questions.
