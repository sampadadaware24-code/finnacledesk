# Requirements: Module 4 — Deciding a Claim in Code

## Goal

Add `decide_claim()` to `claim_rules.py`: a pure Python function that applies three Finance rules to a confirmed expense claim and returns a decision. The function never calls the AI, never reads files, and never touches the database. Because the decision is made in code from the facts on file, it cannot be overridden by text printed on a receipt.

## Functional Requirements

### FR1: Apply FIN-001 — Meal limit by grade
Look up the employee's grade in `rules["meal_limit"]`. If the grade is not found (empty string, unknown value, or any grade not in the rule card), the check **fails** and the claim goes to manager review. If the grade is found, the check passes when `claim["amount"] <= limit`; it fails when `amount > limit`.

The grade arrives as a string (e.g. `"3"`) and the rule card keys are also strings, so the lookup is `rules["meal_limit"].get(claim["grade"])` with no conversion.

**Check record fields:**
- `rule_id`: `"FIN-001"`
- `name`: `"Meal limit for grade"`
- `checked`: a human-readable string showing the amount, the limit, and the grade (e.g. `"₹1,200 against the limit of ₹2,500 for grade 3"`)
- `passed`: `True` if at or under the limit, `False` otherwise (including unknown grade)

**Tests:** `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`

### FR2: Apply FIN-003 — 30-day deadline
Parse `claim["expense_date"]` from its `"YYYY-MM-DD"` string using `datetime.date.fromisoformat()`. Compute the age in calendar days as `(today - expense_date).days`. The check passes when `age <= rules["max_age_days"]`; it fails when `age > max_age_days`. Exactly 30 days old passes; 31 days old fails.

**Check record fields:**
- `rule_id`: `"FIN-003"`
- `name`: `"Submitted within 30 days"`
- `checked`: a human-readable string showing the expense date, today's date, and the age (e.g. `"expense date 2026-11-08, today 2026-12-09, 31 days old"`)
- `passed`: `True` if age ≤ 30, `False` if age > 30

**Tests:** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`

### FR3: Apply FIN-008 — Duplicate check
Before the three checks run, build a set of `(normalised_vendor, expense_date_as_date)` pairs from `earlier_claims`. Normalise vendor names with `" ".join(vendor.upper().split())` to collapse all internal whitespace and remove case differences. This set is built once; each duplicate check is then a single `in` lookup.

For the current claim, normalise its vendor the same way and parse its `expense_date` to `datetime.date`. If the `(vendor, date)` pair is in the set, the check fails and the claim is refused as a duplicate.

Dates in `earlier_claims` may arrive as strings or as `datetime.date` objects; normalise them to `datetime.date` when building the set.

**Check record fields:**
- `rule_id`: `"FIN-008"`
- `name`: `"Not a duplicate"`
- `checked`: a human-readable string identifying what was compared (e.g. `"vendor 'CAFE AROMA' on 2026-12-07"`)
- `passed`: `True` if no matching earlier claim, `False` if a duplicate was found

**Tests:** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`, `test_a_duplicate_wins_over_the_deadline`

### FR4: All three checks always run and are always recorded
All three check records (FIN-001, FIN-003, FIN-008) are always present in `result["checks"]`, in that order, regardless of which checks pass or fail. This is confirmed by `test_a_claim_that_passes_all_three_rules_is_approved` and `test_each_check_says_what_was_compared`.

### FR5: Decision and priority rules
Once all three checks have run and been recorded, the final decision is determined as follows:

1. If FIN-008 failed → `"refused"`, `decided_by = "FIN-008"` (duplicate always wins)
2. Else if FIN-003 failed → `"refused"`, `decided_by = "FIN-003"`
3. Else if FIN-001 failed (over limit or unknown grade) → `"manager_review"`, `decided_by = ""`
4. Else all three passed → `"approved"`, `decided_by = "AUTO-001"`

FIN-008 takes priority over FIN-003: a claim that is both old and a duplicate is refused as a duplicate. Anything not clearly fine (over the limit, unknown grade) goes to `"manager_review"`, never to `"approved"`.

**Tests:** `test_a_claim_that_passes_all_three_rules_is_approved`, `test_a_duplicate_wins_over_the_deadline`

## Guardrails

**G1: No automatic approval for unclear cases**
If the grade is unknown (empty string or not in the rule card), `decide_claim()` returns `"manager_review"`. Code can only approve what it can confirm on the facts; anything ambiguous goes to a person.

**How enforced:** The FIN-001 check fails when `rules["meal_limit"].get(claim["grade"])` returns `None`. A failed FIN-001 check always produces `"manager_review"`, never `"approved"`.

**Test:** `test_no_known_limit_for_the_grade_goes_to_the_manager`

**G2: Decision made in code, not by the AI**
`decide_claim()` is a pure function: no AI call, no file read, no database access, no call to `datetime.now()`. All inputs arrive as arguments. This means no receipt text, however it is phrased, can influence the decision.

**How enforced:** The function signature takes `(claim, rules, earlier_claims, today)` — everything it needs is passed in. The function body contains only arithmetic and set lookups.

**Test:** Every test in `test_module4.py` calls `decide_claim()` directly with controlled inputs and no mocking — the function's purity is what makes this possible.

**G3: Duplicate check uses a set for correctness and speed**
The duplicate set is built once from `earlier_claims` before any checks run. Each check is a single `in` lookup on the set, which is O(1) regardless of how many earlier claims exist. This prevents the duplicate check from becoming slow on large histories and ensures it is consistent.

**How enforced:** `prior = {(normalise(r["vendor"]), to_date(r["expense_date"])) for r in earlier_claims}` is computed once at the top of the function.

## Success Criteria

The module is complete when all four checks pass with real output:

1. `uv run pytest tests/test_module4.py` — all tests pass (quote summary line)
2. `uv run pytest` — all earlier module tests still pass
3. `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` — reply shows "Approved automatically (AUTO-001)"
4. `uv run check.py` — every line passes
