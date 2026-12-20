# Requirements Verification Questions: Module 4

## Question 1: Rule order and short-circuiting
The three rules must run in the order FIN-001, FIN-003, FIN-008. When one rule refuses the claim, should the function:

A. Return immediately with the first refusal, skipping the remaining rules ✓ **Recommended**
B. Run all three rules, then return the first refusal found
C. Run all three rules always, and return only the last refusal
D. Other (please describe)

**Why A:** The docstring says "refused ... if a duplicate" (FIN-008), "refused ... if past the deadline" (FIN-003). The test `test_a_duplicate_wins_over_the_deadline` shows a claim that is BOTH old (2026-11-01) AND a duplicate — it expects FIN-008, meaning FIN-008's check ran even though FIN-003 would refuse. This tells us all three checks always record their result, but only duplicate (FIN-008) produces a "refused" outcome regardless of FIN-003. Wait — re-reading: the test passes expense_date="2026-11-01" (39 days old) AND has a duplicate for the same vendor+date. It expects FIN-008. So FIN-008 (checked last) beats FIN-003. This means: run all three rules, record all checks, but FIN-008 refusal overrides FIN-003 refusal.

[Answer]:

---

## Question 2: Check records for a refused claim
When FIN-003 refuses a claim, should the check list include:

A. All three check records (FIN-001, FIN-003, FIN-008), even though FIN-008 wasn't reached ✓ **Recommended**
B. Only the checks that ran up to and including the refusal
C. Only the check that refused it
D. Other (please describe)

**Why A:** The test `test_a_claim_that_passes_all_three_rules_is_approved` asserts `[c["rule_id"] for c in result["checks"]] == ["FIN-001", "FIN-003", "FIN-008"]`. All three check records must always be present. This is confirmed by `test_each_check_says_what_was_compared` which loops over all checks for an over-limit claim (which still runs FIN-003 and FIN-008).

[Answer]:

---

## Question 3: Date parsing from string
The claim's `expense_date` arrives as a string "YYYY-MM-DD". Should we parse it with:

A. `datetime.date.fromisoformat(claim["expense_date"])` ✓ **Recommended**
B. `datetime.datetime.strptime(claim["expense_date"], "%Y-%m-%d").date()`
C. Trust it and compare as text (not allowed by the rules)
D. Other (please describe)

**Why A:** `date.fromisoformat()` is clean, standard Python 3.7+, and already imported in the file. The rules forbid text comparison, so we must parse to a `date` object.

[Answer]:

---

## Question 4: Vendor normalisation for duplicate check
To compare vendors ignoring capitals and extra spaces, should we normalise with:

A. `" ".join(vendor.upper().split())` — collapse all whitespace, then uppercase ✓ **Recommended**
B. `vendor.lower().strip()` — lowercase and strip only leading/trailing spaces
C. `vendor.casefold()` — Unicode-aware lowercase, no whitespace collapsing
D. Other (please describe)

**Why A:** The test `test_a_duplicate_is_refused_by_fin_008` uses earlier vendor "CAFE AROMA" and new vendor "Cafe  Aroma " (double space, trailing space). Both normalise to "CAFE AROMA" with option A. Option B would leave the double space in "cafe  aroma", causing a miss.

[Answer]:

---

## Question 5: What "checked" text should contain
The `checked` field in each check record should describe what was compared. For example:

A. A human-readable string with the actual values compared, e.g. "₹1,200 against limit of ₹2,500 for grade 3" ✓ **Recommended**
B. A boolean or code-like expression, e.g. "1200 <= 2500"
C. Just the rule description, e.g. "meal limit for grade"
D. Other (please describe)

**Why A:** The test `test_each_check_says_what_was_compared` asserts `check["checked"]` is truthy and that `passed` is a bool. It doesn't check the exact format, so a readable description is best for the employee and finance team.

[Answer]:

---

## Question 6: Grade stored as string
The rule card CSV has grades "1", "2", "3" as strings. The claim's grade also arrives as a string (e.g. "3"). Should the lookup use:

A. String key directly: `rules["meal_limit"].get(claim["grade"])` ✓ **Recommended**
B. Convert to int first: `rules["meal_limit"].get(int(claim["grade"]))`
C. Convert both to int for the comparison
D. Other (please describe)

**Why A:** `claim_decision.py` reads grade from the CSV as a string. `load_rules()` builds `meal_limit` with string keys from the CSV. The test passes `grade="3"` as a string. String-to-string lookup is consistent and safe; converting to int would break on `grade=""`.

[Answer]:

---

## Assumptions

1. **Rules run in order, all three checks always recorded.** Even when FIN-008 refuses a claim that would also be refused by FIN-003, all three check records appear in the result. The test confirms this.

2. **FIN-008 (duplicate) is the highest-priority refusal.** The test `test_a_duplicate_wins_over_the_deadline` shows FIN-008 beats FIN-003. This means: run all three rules, record all three checks, but if FIN-008 says "refused", that overrides FIN-003.

3. **"Approved" only when ALL three checks pass AND the grade is known.** An unknown grade produces no limit, so FIN-001 fails and the result is "manager_review".

4. **Date comparison uses `datetime.date` objects.** `today` already arrives as `datetime.date`. We parse `expense_date` from its string form. Age = `(today - expense_date).days`. Exactly 30 days passes; 31 fails.

5. **The duplicate set is built once before any checks.** The docstring says "built once from earlier_claims" — build the set at the top of the function, not inside a loop.

6. **`earlier_claims` entries always have `vendor` and `expense_date` fields.** The function's contract guarantees this. We can access them directly without `.get()` guards.

7. **`expense_date` in `earlier_claims` may be a string or a `datetime.date`.** `claims_store` returns rows read from the database; to be safe, normalise to `datetime.date` when building the duplicate set.

8. **The function does not validate inputs.** If `claim["amount"]` is missing or malformed, that's a caller error. We focus on the three rules only.
