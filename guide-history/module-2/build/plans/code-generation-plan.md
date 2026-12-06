# Module 2: Code Generation Plan

## Implementation Steps

### Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Find all rule headings using `RULE_ID_PATTERN.finditer(text)`
- [x] Extract position, rule_id, and title from each match
- [x] Loop through matches to build rules list
- [x] For each rule, slice text from end of its heading to start of next heading (or EOF for last rule)
- [x] Strip whitespace from each rule's text
- [x] Build full_content as `f"{rule_id} {title}\n\n{text}"`
- [x] Return list of dicts with keys: rule_id, title, text, full_content

**Explanation:** We use `finditer()` to get both the matched groups (rule_id, title) and the position of each heading. Then we can slice the text between consecutive headings. For the last rule, we slice from its heading to `len(text)`.

---

### Step 2: Test `split_into_rules()` with pytest
- [x] Run `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules -v`
- [x] Run `uv run pytest tests/test_module2.py::test_each_rule_has_its_id_title_and_text -v`
- [x] Verify both tests pass

**Explanation:** Testing after each function ensures we catch issues early. These tests validate rule count, structure, and boundary correctness.

---

### Step 3: Implement `search()` in `handbook_search.py`
- [x] Call `embedding = embed_question(question)` to get the question vector
- [x] Call `collection = open_collection()` to get the ChromaDB collection
- [x] Query: `results = collection.query(query_embeddings=[embedding], n_results=TOP_K, include=["metadatas", "documents", "distances"])`
- [x] Extract first element from each result list: `ids[0]`, `distances[0]`, `metadatas[0]`
- [x] Build passages list by zipping parallel arrays
- [x] For each passage, compute score as `max(0, min(1, 1 - distance))`
- [x] Return passages with rule_id, title, text, source (from metadata) and score

**Explanation:** Chroma's query returns nested lists (batch format). We want the first batch. The score formula `1 - distance` converts cosine distance to similarity, with clamping for safety.

---

### Step 4: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Build set of found IDs: `found_ids = {p["rule_id"] for p in passages}`
- [x] Find all rule IDs in reply: `matches = RULE_ID.findall(reply)`
- [x] Loop through matches, keeping only those in `found_ids`
- [x] Track seen IDs to avoid duplicates
- [x] Return list of unique IDs in order of first appearance

**Explanation:** Using a set for found_ids gives O(1) lookup. We preserve order from the reply while deduplicating, which matches the test expectations.

---

### Step 5: Test search and filtering with pytest
- [ ] Run `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first -v`
- [ ] Run `uv run pytest tests/test_module2.py::test_passages_are_best_first_with_all_their_fields -v`
- [ ] Run `uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept -v`
- [ ] Run `uv run pytest tests/test_module2.py::test_a_made_up_rule_is_never_shown_as_a_source -v`
- [ ] Verify all tests pass

**Explanation:** These tests use fake embeddings and mock data to validate search ranking, score calculation, and ID filtering logic.

---

### Step 6: Run full test suite
- [ ] Run `uv run pytest tests/test_module2.py`
- [ ] Verify all tests pass except the live test (which is skipped)
- [ ] Check for the pytest summary line showing pass count

**Explanation:** This confirms all three functions work together correctly. The live test requires a real API key and index, so it's skipped in normal testing.

---

### Step 7: Build the real index
- [ ] Run `uv run build_index.py`
- [ ] Verify it completes without errors
- [ ] Check that the output ends with "Rules indexed: 12"
- [ ] Verify `chroma_data/` directory is created

**Explanation:** This is the integration test for `split_into_rules()`. The build script downloads the handbook, splits it, embeds each rule, and stores in ChromaDB. If it shows 12 rules, our parsing works correctly.

---

### Step 8: Test with real questions via CLI
- [ ] Run `uv run ask.py "What is my meal limit?" --as E012`
- [ ] Verify the reply cites FIN-001
- [ ] Check that citations list only contains rule IDs mentioned in the reply
- [ ] Run `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [ ] Verify no citation for FIN-099 appears in the output

**Explanation:** These are end-to-end tests using the real Gemini API, real embeddings, and the real ChromaDB index. They verify the full RAG pipeline: search → provide context → generate answer → filter citations.

---

### Step 9: Run the full system check
- [ ] Run `uv run check.py`
- [ ] Verify every check shows "PASS"
- [ ] Pay special attention to "Handbook Index (Module 2)" check

**Explanation:** The check script validates environment setup, all endpoints, Gemini API, LangSmith tracing, and the handbook index. Every line must pass for the module to be complete.

---

### Step 10: Review and document
- [ ] Review all three implemented functions for clarity
- [ ] Ensure no debug prints or temporary code remains
- [ ] Update audit.md with completion entry
- [ ] Update guide-state.md to reflect Code and Test Run completion

**Explanation:** Final cleanup ensures production-ready code and complete documentation for the student's portfolio.

---

## Code Style Notes

- **Type hints:** Use Python 3.12+ type hints (e.g., `list[dict]` not `List[dict]`)
- **Error handling:** Trust the given functions; don't add try/except unless necessary
- **Comments:** Add brief explanatory comments for the regex and scoring logic
- **Variable names:** Use clear names like `rule_id`, `passage`, `found_ids`
- **Formatting:** Follow existing code style (4-space indent, blank lines between functions)

---

## Explanation for Student

**Why we split the handbook:** Each Finance rule needs to be a separate searchable chunk. When someone asks "What's my meal limit?", we want to find just the FIN-001 rule, not the entire handbook. This is called "chunking" in RAG systems.

**Why we use embeddings:** Embeddings are vectors (lists of numbers) that capture meaning. Similar meanings have similar vectors. We can measure similarity using cosine distance—imagine two arrows: if they point in similar directions, the concepts are related.

**Why we filter rule IDs:** AI models sometimes "hallucinate" (make up information). If Gemini says "See FIN-099" but that rule doesn't exist, finance staff waste time searching for it. By checking every cited rule against what we actually found, we ensure every source is real and relevant.

**The RAG flow:**
1. User asks: "What is my meal limit?"
2. We embed the question (turn it into a vector)
3. We search for the 5 closest handbook passages (by vector similarity)
4. We show those passages to Gemini as context
5. Gemini writes an answer based on the passages
6. We filter the citations to keep only real rule IDs
7. The user sees the answer with verifiable sources

This way, answers come from the company's actual policies, not from what Gemini learned during training.
