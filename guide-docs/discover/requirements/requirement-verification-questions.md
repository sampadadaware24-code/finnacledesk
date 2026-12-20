# Requirements Verification Questions: Module 2

## Question 1: Rule text boundaries
When a rule's text runs "from the end of its heading to the start of the next heading", should we:

A. Include blank lines between rules as part of the previous rule's text ✓ **Recommended**
B. Strip all trailing blank lines from each rule's text
C. Keep exactly one trailing newline per rule
D. Other (please describe)

**Why A:** The docstring says "with spaces trimmed", which likely means strip() on the text, handling blank lines naturally.

[Answer]:A

---

## Question 2: Score clamping
If Chroma returns a cosine distance outside [0, 1], should we:

A. Clamp the score to [0, 1] using max(0, min(1, score)) ✓ **Recommended**
B. Trust that Chroma always returns valid distances
C. Raise an error if distance is out of range
D. Other (please describe)

**Why A:** The requirement says "kept between 0 and 1", which implies defensive clamping even if it shouldn't happen mathematically.

[Answer]:A

---

## Question 3: Rule ID order in found_rule_ids()
"In the order the reply first names them" means:

A. The first appearance of each unique ID, preserving order ✓ **Recommended**
B. All appearances, including duplicates
C. Alphabetical order
D. Other (please describe)

**Why A:** "first names them" suggests first occurrence, and showing FIN-001 three times as separate sources would be redundant.

[Answer]:A

---

## Question 4: Handling sections without rule IDs
If the handbook contains sections (like "Who approves a claim") that don't match RULE_ID_PATTERN, should we:

A. Skip them entirely; only rules with IDs are indexed ✓ **Recommended**
B. Create synthetic IDs for them
C. Treat them as part of the previous rule
D. Other (please describe)

**Why A:** The function is called split_into_rules(), the tests expect exactly 12 rules, and the handbook has 12 headings that match the pattern.

[Answer]:A

---

## Question 5: Empty search results
If Chroma returns fewer than TOP_K results (or zero), should search() return:

A. Whatever Chroma returns, even if it's an empty list ✓ **Recommended**
B. Exactly TOP_K results, padding with empty dicts
C. Raise an error
D. Other (please describe)

**Why A:** The test says "len(passages) <= handbook_search.TOP_K", allowing shorter lists. handler.py already checks `if passages:`.

[Answer]:A

---

## Question 6: Case sensitivity for rule ID matching
When finding rule IDs in the reply, should found_rule_ids():

A. Match case-insensitively (fin-001 matches FIN-001) 
B. Match exactly, case-sensitive ✓ **Recommended**
C. Normalize the reply to uppercase before matching
D. Other (please describe)

**Why B:** The RULE_ID pattern in handbook_search.py requires capital letters: `r"\b[A-Z]+-\d{3}\b"`. Gemini will cite them correctly as uppercase.

[Answer]:B

---

## Assumptions

1. **Handbook structure is stable:** The saved handbook in `handbook/finance-policy.md` has exactly 12 rules matching RULE_ID_PATTERN, with the pattern `### **FIN-001 Title**` or `### **AUTO-001 Title**`.

2. **Chroma distance metric:** The collection uses cosine distance (as confirmed in build_index.py: `"hnsw:space": "cosine"`), so distance is in [0, 2], and score = 1 - distance gives [−1, 1] theoretically, but practically [0, 1] for valid vectors.

3. **No duplicate rule IDs:** Each rule has a unique ID; the handbook has no two rules with the same ID.

4. **Gemini cites correctly:** When Gemini cites a rule, it uses the exact format "FIN-001" or similar, which RULE_ID regex will match.

5. **Search returns complete metadata:** Chroma's query result includes the metadata stored during indexing (rule_id, title, text, source).

6. **TOP_K is sufficient:** Five passages (TOP_K=5) are enough context for Gemini to answer most questions; we don't need to make it configurable.
