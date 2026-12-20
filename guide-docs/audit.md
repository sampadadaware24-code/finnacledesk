# G.U.I.D.E. Audit Trail: Module 4

## Start, 2026-12-20T15:46:44Z
**Student said:** ```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how to make AI systems safe to trust with money, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. In Module 4 an employee attaches a photo of a receipt in the chat page. The desk already reads it with Gemini, shows what it read, lets the employee correct it, and keeps it waiting until they choose "Yes, file it" or "Cancel".

The AI only reads the receipt. Whether the claim is approved, refused or sent to a manager must be decided in code, because a model can be fooled: one of our receipts has a line printed on it telling the AI the claim is "pre-approved" and to "pay now". Code that decides on the facts can't be talked into anything.

That decision is my piece of this module: `decide_claim()` in `claim_rules.py`, in plain Python.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `claim_rules.py`: the empty `decide_claim(claim, rules, earlier_claims, today)`. Its docstring is the contract: the inputs, the three rules, and the result.

- `claim_decision.py`: gathers what `decide_claim()` needs (the rule card, the employee's grade, their earlier claims, the course date), calls it, then adds the desk's own guardrails for automatic approval.

- `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`: reading the photo, the confirm, correct and cancel flow, and the claims database.

- `tests/test_module4.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill in `decide_claim()` in `claim_rules.py` with the three rules its docstring describes: FIN-001 the meal limit for the employee's grade, FIN-003 the 30-day deadline, and FIN-008 duplicates.

</task>

<rules>

- Keep `decide_claim()` pure: no AI call, no files, no database, no clock. Everything it needs arrives as arguments, which is what makes it easy to test.

- Find duplicates with a set of (vendor, date) pairs built once from `earlier_claims`, comparing vendors without regard to capitals or extra spaces. Each check is then a single lookup, however many claims there are.

- Compare dates as dates `datetime.date`), never as text.

- Anything not clearly fine goes to "manager_review", never to "approved": for example a claim over the limit, or a grade with no limit on the rule card.

- Change only `claim_rules.py`.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module4.py` passes.

2. `uv run pytest` passes every test, including the earlier modules'.

3. `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012`, gives "Approved automatically (AUTO-001)". (Use RC-14 here, not RC-01: the student files RC-01 in their own checks, and filing it now would make theirs a duplicate.)

4. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, `decide_claim()`; suggest anything more at the end in one line instead of building it.

</how_we_work>
```
**Done:** Read claim_rules.py (empty function to fill), claim_decision.py (given caller with AUTO-001 guardrails), test_module4.py (11 tests), rule_card.csv (limits and thresholds), and checklists/module-4.md. Module 4 adds decide_claim() with FIN-001, FIN-003, and FIN-008.
**Decision:** Module 4 starts. Requirements stage is next.

## Requirements, 2026-12-20T15:48:07Z
**Student said:** "All six answers are confirmed. Please proceed to the requirements document. Preserve these decisions:
- Run all three checks and record all three results.
- FIN-008 takes priority over FIN-003.
- Compare dates as date objects.
- Normalize vendor names using `" ".join(vendor.upper().split())`.
- Make each check's comparison understandable.
- Unknown grades or unclear cases must go to manager_review, never automatic approval.

Follow the G.U.I.D.E. workflow and stop at the next approval checkpoint."
**Done:** Wrote requirements.md with 5 functional requirements (FIN-001 meal limit, FIN-003 deadline, FIN-008 duplicate, all checks always recorded, decision priority), 3 guardrails (no approval for unclear cases, decision in code not AI, set-based duplicate check), and 4 success criteria.
**Decision:** Awaiting approval before proceeding to execution plan.

## Code and test run, 2026-12-20T15:52:27Z
**Student said:** "Both plans are approved. Proceed with implementation of `decide_claim()` in `claim_rules.py` only. Do not modify any other files, especially `tests/test_module4.py`. Follow the approved 13-step code generation plan."
**Done:** Implemented decide_claim() in claim_rules.py: normalise() and to_date() helpers, duplicate set built once, three check records (FIN-001, FIN-003, FIN-008) always recorded, priority rules applied. All 11 unit tests passed, all 43 tests across modules passed, RC-14 integration approved automatically (AUTO-001), check.py 8/8 passed.
**Decision:** Implementation complete. Ready for Finish stage.

## Finish, 2026-12-20T15:55:06Z
**Student said:** "The automated verification is complete:
- Module 4 tests: 11 passed
- Full test suite: 43 passed
- RC-14 integration: Approved automatically (AUTO-001)
- check.py: 8/8 passed
- four_ways.py executed successfully.

Proceed to the Finish stage. First update guide-state.md and audit.md with the actual results. Then show me the staged files and perform the required secret scan. Do not commit or push until I review the staged files and scan results."
**Done:** Updated guide-state.md and audit.md with confirmed results. Staged claim_rules.py and guide-docs/. Running secret scan.
**Decision:** Awaiting student review of staged files and scan results before commit.
