# Code Generation Plan: Module 2

## Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Import `re` at the top (already imported, verify it's there)
- [x] Use `re.finditer(RULE_ID_PATTERN, text)` to find all rule headings with their positions
- [x] Convert matches to a list to access them by index
- [x] Loop through matches, for each one:
  - [x] Extract `rule_id` from group 1 and `title` from group 2
  - [x] Find the start position: end of the current match (after the heading line)
  - [x] Find the end position: start of the next match, or end of text if this is the last rule
  - [x] Slice text from start to end, then `.strip()` to remove leading/trailing whitespace
  - [x] Build `full_content` as `f"{rule_id} {title}\n\n{text}"`
  - [x] Append dict with `rule_id`, `title`, `text`, `full_content` to results list
- [x] Return the results list

## Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `embedding = embed_question(question)` to get the question vector
- [x] Call `collection = open_collection()` to get the Chroma collection
- [x] Query Chroma: `result = collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- [x] Extract from result: `ids[0]`, `distances[0]`, `metadatas[0]` (Chroma wraps in lists)
- [x] Check if results are empty; if so, return empty list `[]`
- [x] Loop through results using `zip(ids, distances, metadatas)`:
  - [x] Calculate `score = max(0.0, min(1.0, 1 - distance))` (clamp to [0, 1])
  - [x] Build passage dict with `rule_id` (from metadata), `title`, `text`, `source`, and `score`
  - [x] Append to passages list
- [x] Return passages list (already in best-first order from Chroma)

## Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Use `RULE_ID.findall(reply)` to find all rule IDs mentioned in the reply
- [x] Build a set of passage IDs: `passage_ids = {p["rule_id"] for p in passages}`
- [x] Initialize empty result list and a set to track seen IDs
- [x] Loop through the found IDs in order:
  - [x] If ID is in `passage_ids` and not yet seen:
    - [x] Add ID to result list
    - [x] Add ID to seen set
- [x] Return the result list

## Step 4: Run unit tests
- [x] Execute `uv run pytest tests/test_module2.py`
- [x] Verify all tests pass (live test will be skipped without RUN_LIVE=1)
- [x] If any test fails, debug and fix before proceeding

## Step 5: Build the index
- [x] Execute `uv run build_index.py`
- [x] Verify it ends with "Rules indexed: 12"
- [x] Check that `chroma_data/` directory is created

## Step 6: Run integration tests
- [x] Execute `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify the response cites FIN-001
- [x] Verify all citations listed are rules the reply actually mentions
- [x] Execute `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify FIN-099 does not appear in citations

## Step 7: Run style check
- [x] Execute `uv run check.py`
- [x] Verify every line passes
- [x] Fix any style issues if needed

## Implementation Notes

- Use only the given patterns: `RULE_ID_PATTERN` in build_index.py and `RULE_ID` in handbook_search.py
- Do not modify the given functions: `download_handbook()`, `clean_markdown()`, `embed_passages()`, `build_index()`, `open_collection()`, `embed_question()`
- Do not modify `handler.py`, `main.py`, `ui/`, or `tests/test_module2.py`
- Keep all existing imports and constants unchanged
- Follow the existing code style (docstrings, type hints where present, variable naming)
