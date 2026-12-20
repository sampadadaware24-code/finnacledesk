# Execution Plan: Module 2

## Files to Change

### 1. `build_index.py` — Implement `split_into_rules()`
**What:** Fill the function that splits cleaned handbook text into 12 rule passages.

**How:** 
- Use `RULE_ID_PATTERN` (already given: `r'### \*\*([A-Z]+-\d{3}) (.+?)\*\*'`) to find all matches with `re.finditer()`
- Each match gives a rule ID (group 1) and title (group 2), plus the position where the heading starts
- Extract text from the end of one heading to the start of the next (or end of file for the last rule)
- Strip leading/trailing spaces from the text
- Build `full_content` as `f"{rule_id} {title}\n\n{text}"`
- Return a list of dicts, each with `rule_id`, `title`, `text`, `full_content`

**Why this approach:** The pattern is already given, regex gives us positions for slicing, and the tests confirm the structure (12 rules, FIN-001 text doesn't include FIN-003).

### 2. `handbook_search.py` — Implement `search()`
**What:** Find the TOP_K=5 closest handbook passages to a question.

**How:**
- Call `embed_question(question)` to get the question's embedding vector
- Call `open_collection()` to get the Chroma collection
- Query the collection with `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- Extract `ids`, `distances`, and `metadatas` from the result
- For each result, build a passage dict with `rule_id`, `title`, `text`, `source` (from metadata) and `score` (1 - distance, clamped to [0, 1])
- Return the list of passages (already in best-first order from Chroma)

**Why this approach:** The given helpers do the hard work (embedding, opening collection). Chroma's query method returns results best-first. We just need to transform distances into scores and package the metadata.

### 3. `handbook_search.py` — Implement `found_rule_ids()`
**What:** Extract rule IDs from the reply that the search actually found, in reply order, no duplicates.

**How:**
- Use `RULE_ID.findall(reply)` to find all rule IDs the reply mentions (regex is already given: `r"\b[A-Z]+-\d{3}\b"`)
- Build a set of rule IDs from the passages: `{p["rule_id"] for p in passages}`
- Iterate through the found IDs in order, keeping only those in the passages set
- Track seen IDs to avoid duplicates
- Return the filtered list

**Why this approach:** Plain Python, no AI call. The regex finds all mentions, the set filters to real IDs, and tracking seen IDs ensures uniqueness while preserving order.

## Tests to Run

1. **Unit tests:** `uv run pytest tests/test_module2.py` — Six tests covering splitting, searching, and filtering
2. **Build test:** `uv run build_index.py` — Should end with "Rules indexed: 12"
3. **Integration test 1:** `uv run ask.py "What is my meal limit?" --as E012` — Should cite FIN-001
4. **Integration test 2:** `uv run ask.py "What does rule FIN-099 say?" --as E012` — Should show no citation for FIN-099
5. **Style check:** `uv run check.py` — All lines must pass

## What This Plan Does NOT Include

- No changes to the given helpers: `download_handbook()`, `clean_markdown()`, `embed_passages()`, `build_index()` in `build_index.py`
- No changes to `open_collection()` or `embed_question()` in `handbook_search.py`
- No changes to `handler.py`, `main.py`, `ui/`, or the locked test file `tests/test_module2.py`
- No changes to Chroma settings (cosine distance, collection name, data directory)
- No changes to the embedding model or task types (RETRIEVAL_DOCUMENT for indexing, RETRIEVAL_QUERY for search)
- No new configuration files or environment variables

This is one unit of work: three functions that implement RAG over the handbook, following the existing patterns and using the given infrastructure.
