# Requirements: Module 2 — RAG over the handbook

## Goal

Enable FinnacleDesk to answer Finance questions using the company handbook instead of Gemini's general knowledge. The desk searches the handbook for rules closest to the question, gives them to Gemini as context, and shows as sources only the rules that the search actually found. This allows the finance team to verify every answer against the source rules.

## Functional Requirements

### FR1: Split handbook into indexed rules
The handbook is split into 12 individual rules, each identified by a pattern like `### **FIN-001 Meals**`. Each rule becomes one passage with four fields:
- `rule_id`: the ID (e.g., "FIN-001")
- `title`: the title (e.g., "Meals")
- `text`: the rule's content, from the end of its heading to the start of the next heading, with leading and trailing spaces trimmed
- `full_content`: formatted as `"{rule_id} {title}\n\n{text}"` for embedding

Sections without a rule ID (such as "Who approves a claim") are skipped.

**Test:** `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules` passes, confirming 12 unique rules. The test `test_each_rule_has_its_id_title_and_text` confirms FIN-001's text contains "2,500" (its own limit) but not "FIN-003" (the next rule).

### FR2: Search by semantic similarity
Given a question, the system embeds it using Gemini's embedding model (task type RETRIEVAL_QUERY), queries the Chroma collection (cosine distance), and returns the TOP_K=5 closest passages, best match first. Each passage includes:
- `rule_id`, `title`, `text`, `source` (from metadata)
- `score`: closeness from 0 (unrelated) to 1 (identical meaning), calculated as `1 - distance` and clamped to [0, 1]

If Chroma finds fewer than 5 results, return what it found (including an empty list if nothing matched).

If the handbook index is missing, the given `open_collection()` function raises `FileNotFoundError` with the message "The handbook index is missing. Please run: uv run build_index.py".

**Test:** `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first` uses a fake embedder that points at FIN-003, confirming it ranks first with a score above 0.99. The test `test_passages_are_best_first_with_all_their_fields` checks scores are descending and all fields are present. The live test `test_live_the_meal_question_finds_fin_001` (run with RUN_LIVE=1) confirms "What is my meal limit?" finds FIN-001 in the top 3.

### FR3: Filter citations to real rule IDs
Given Gemini's reply and the passages the search found, extract every rule ID the reply mentions (using the regex `\b[A-Z]+-\d{3}\b`) that also appears in the passages, in the order the reply first names them. Each ID appears at most once. A made-up ID such as FIN-099 is never returned, so the desk never shows it as a source.

**Test:** `uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept` confirms the reply "Per FIN-099 and FIN-001..." with passages [FIN-001, FIN-003] returns only ["FIN-001"]. The test `test_a_made_up_rule_is_never_shown_as_a_source` mocks the full handler flow to confirm FIN-099 is not in the citations list.

## Guardrails

**G1: No hallucinated sources**
The desk shows only rule IDs that the search actually found. This is enforced by `found_rule_ids()`, which filters the reply's citations against the passages list. No AI call is used for this filtering; it is plain Python string matching.

**Test:** `uv run ask.py "What does rule FIN-099 say?" --as E012` shows zero citations (or only citations for other rules Gemini mentions that the search did find). The reply may say "I don't have that rule" but FIN-099 never appears as a source.

**G2: Handbook structure preserved**
Each rule's text ends at the next heading, not beyond it, so no rule swallows content from the next rule. This is enforced by `split_into_rules()`, which uses regex to find heading positions and slices text between them.

**Test:** `uv run pytest tests/test_module2.py::test_each_rule_has_its_id_title_and_text` confirms FIN-001's text does not contain "FIN-003".

**G3: Repeatable builds**
The same handbook produces the same 12 rules every time `build_index.py` runs. This is enforced by deterministic regex splitting and consistent ordering (handbook order).

**Test:** `uv run build_index.py` ends with "Rules indexed: 12" every time.

## Success Criteria

The module is complete when all five checks pass:

1. `uv run pytest tests/test_module2.py` — all tests pass (live test skipped without RUN_LIVE=1)
2. `uv run build_index.py` — ends with "Rules indexed: 12"
3. `uv run ask.py "What is my meal limit?" --as E012` — cites FIN-001, and all citations are rules the reply mentions
4. `uv run ask.py "What does rule FIN-099 say?" --as E012` — shows no citation for FIN-099
5. `uv run check.py` — every line passes (style, imports, no syntax errors)
