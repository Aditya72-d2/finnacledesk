# Module 2: Requirement Verification Questions — Answered

## Question 1: Rule text boundaries

**[Answer]: AA) The heading is excluded; text starts after the heading line and ends just before the next heading (trimmed).**

The heading is stored separately in the `rule_id` and `title` fields. The `text` field contains only the content following the heading, with surrounding whitespace trimmed. The `full_content` field reconstructs the complete content using:

```python
full_content = f"{rule_id} {title}\n\n{text}"
```

## Question 2: Cosine distance to score conversion

**[Answer]: AA) Clamp the score to the [0, 1] range using `max(0, min(1, 1 - distance))`.**

This guarantees that every returned score stays within the required range, even if a distance is outside the expected range. Do not raise an error or assume the distance will always be within bounds.

## Question 3: Rule ID extraction order

**[Answer]: AA) Return each rule ID only once, at the position where it first appears in the reply.**

Preserve the order of first appearance in the reply and remove later duplicates. Do not sort the IDs alphabetically.

## Question 4: Case sensitivity for rule ID matching

**[Answer]: AA) Case-sensitive matching. Only uppercase rule IDs such as `FIN-001` should match; lowercase `fin-001` should not.**

Use the uppercase pattern specified in the question: `r"\b[A-Z]+-\d{3}\b"`.

## Question 5: Handling rules at the end of the handbook

**[Answer]: AA) The end of the file.**

For the last rule (`AUTO-001`), extract the text from after its heading through the end of the handbook, then trim surrounding whitespace. There is no next heading to act as a boundary.

---

## Assumptions — Review

The following assumptions are consistent with the information provided in the questions, subject to these clarifications:

1. **Handbook structure:** Accept, provided the actual handbook has all 12 rules using the stated heading format `### **[ID] [Title]**` and that format matches `RULE_ID_PATTERN`. If the source handbook contains exceptions, handle them rather than silently skipping them.
2. **Chroma query structure:** Accept. Treat `ids`, `distances`, `metadatas`, and `documents` as parallel result lists returned by `collection.query()`. Keep corresponding entries aligned.
3. **TOP_K:** Accept. Return no more than `TOP_K = 5` passages; return fewer when fewer matches are available.
4. **Passage metadata:** Accept, provided `build_index.py` actually writes `rule_id`, `title`, `text`, and `source` for each passage. Use the metadata fields defined by the index builder.
5. **Empty questions:** Accept only if the caller really validates the input before calling `search()`. The `search()` function need not duplicate validation if upstream validation is guaranteed by the existing application flow.
6. **Standalone rule IDs:** Accept. The word-boundary pattern `r"\b[A-Z]+-\d{3}\b"` prevents partial matches such as `MYFIN-001X` and enforces uppercase matching.

## Additional implementation constraints

- Preserve first-occurrence order when returning unique rule IDs.
- Clamp every computed score to `[0, 1]`.
- Trim extracted rule text; do not include the heading in the `text` field.
- For the final rule, use end-of-file as the extraction boundary.
- Do not change the handbook, tests, or unrelated starter files unless the module instructions explicitly authorize it.

    