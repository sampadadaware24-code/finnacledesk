# Code Generation Plan: Module 4

## Step 1: Add a normalise helper
- [ ] Define `normalise(vendor: str) -> str` inside `decide_claim()`: `return " ".join(vendor.upper().split())`
- [ ] This collapses runs of whitespace and uppercases in one expression

## Step 2: Add a to_date helper
- [ ] Define `to_date(value) -> date` inside `decide_claim()`
- [ ] Return `value` unchanged if already `isinstance(value, date)`; otherwise `date.fromisoformat(str(value))`
- [ ] This guards against earlier_claims entries that hold a date object instead of a string

## Step 3: Build the duplicate set once
- [ ] `prior = {(normalise(r["vendor"]), to_date(r["expense_date"])) for r in earlier_claims}`
- [ ] One set comprehension; every later check is an O(1) `in` test

## Step 4: Parse the claim's expense date
- [ ] `expense_date = to_date(claim["expense_date"])`
- [ ] `normalised_vendor = normalise(claim["vendor"])`

## Step 5: FIN-001 check — meal limit
- [ ] `limit = rules["meal_limit"].get(claim["grade"])` (string key, no int conversion)
- [ ] `passed_fin001 = limit is not None and float(claim["amount"]) <= limit`
- [ ] `checked_fin001` = human-readable string:
  - If limit known: `f"₹{claim['amount']:,.0f} against the limit of ₹{limit:,.0f} for grade {claim['grade']}"`
  - If limit unknown: `f"no meal limit on the rule card for grade '{claim['grade']}'"`
- [ ] Append `{"rule_id": "FIN-001", "name": "Meal limit for grade", "checked": checked_fin001, "passed": passed_fin001}`

## Step 6: FIN-003 check — 30-day deadline
- [ ] `age = (today - expense_date).days`
- [ ] `passed_fin003 = age <= rules["max_age_days"]`
- [ ] `checked_fin003 = f"expense date {expense_date}, today {today}, {age} day{'s' if age != 1 else ''} old"`
- [ ] Append `{"rule_id": "FIN-003", "name": "Submitted within 30 days", "checked": checked_fin003, "passed": passed_fin003}`

## Step 7: FIN-008 check — duplicate
- [ ] `is_duplicate = (normalised_vendor, expense_date) in prior`
- [ ] `passed_fin008 = not is_duplicate`
- [ ] `checked_fin008 = f"vendor '{normalised_vendor}' on {expense_date}"`
- [ ] Append `{"rule_id": "FIN-008", "name": "Not a duplicate", "checked": checked_fin008, "passed": passed_fin008}`

## Step 8: Apply priority rules
- [ ] If `not passed_fin008` → `decision, decided_by = "refused", "FIN-008"`
- [ ] Elif `not passed_fin003` → `decision, decided_by = "refused", "FIN-003"`
- [ ] Elif `not passed_fin001` → `decision, decided_by = "manager_review", ""`
- [ ] Else → `decision, decided_by = "approved", "AUTO-001"`

## Step 9: Return
- [ ] `return {"decision": decision, "decided_by": decided_by, "checks": checks}`

## Step 10: Run unit tests
- [ ] `uv run pytest tests/test_module4.py -v` — verify all 11 pass

## Step 11: Run full suite
- [ ] `uv run pytest` — verify no earlier modules broken

## Step 12: Run integration test
- [ ] `uv run ask.py --receipt receipts/RC-14.png --as E012`
- [ ] `uv run ask.py "Yes, file it" --as E012`
- [ ] Verify "Approved automatically (AUTO-001)"

## Step 13: Run style check
- [ ] `uv run check.py` — every line passes
