# Execution Plan: Module 4

## Files to Change

### 1. `claim_rules.py` — Implement `decide_claim()`

**What:** Fill the one function that decides a confirmed expense claim using three Finance rules.

**How:**

1. Define a helper `normalise(vendor)` inline: `" ".join(vendor.upper().split())`
2. Define a helper `to_date(value)` inline: return `value` if already `datetime.date`, else `datetime.date.fromisoformat(value)`
3. Build the duplicate set once: `{(normalise(r["vendor"]), to_date(r["expense_date"])) for r in earlier_claims}`
4. Parse the claim's expense date: `to_date(claim["expense_date"])`
5. Run FIN-001 — look up the meal limit for the grade; record the check
6. Run FIN-003 — compute age in days; record the check
7. Run FIN-008 — look up `(normalised_vendor, expense_date)` in the set; record the check
8. Apply priority rules to produce `decision` and `decided_by`
9. Return `{"decision": ..., "decided_by": ..., "checks": [fin001_check, fin003_check, fin008_check]}`

**Why this approach:** One pass, three checks, one set lookup. Pure Python with no I/O.

## Tests to Run

1. **Unit tests:** `uv run pytest tests/test_module4.py` — 11 tests for all rule branches
2. **Full suite:** `uv run pytest` — confirm no earlier modules broken
3. **Integration:** `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012`
4. **Style check:** `uv run check.py`

## What This Plan Does NOT Include

- No changes to `claim_decision.py`, `claims_store.py`, `receipt_reader.py`, `receipt_flow.py`, `handler.py`
- No changes to `tests/test_module4.py` (locked)
- No new dependencies
