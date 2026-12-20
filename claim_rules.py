"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Steps 1-2: inline helpers
    def normalise(vendor: str) -> str:                           # ✓ Step 1
        return " ".join(vendor.upper().split())

    def to_date(value) -> date:                                  # ✓ Step 2
        if isinstance(value, date):
            return value
        return date.fromisoformat(str(value))

    # Step 3: build the duplicate set once
    prior = {                                                     # ✓ Step 3
        (normalise(r["vendor"]), to_date(r["expense_date"]))
        for r in earlier_claims
    }

    # Step 4: parse the claim's expense date and vendor
    expense_date = to_date(claim["expense_date"])                 # ✓ Step 4
    normalised_vendor = normalise(claim["vendor"])

    checks = []

    # Step 5: FIN-001 — meal limit by grade
    limit = rules["meal_limit"].get(claim["grade"])              # ✓ Step 5
    amount = float(claim["amount"])
    if limit is None:
        passed_fin001 = False
        checked_fin001 = f"no meal limit on the rule card for grade '{claim['grade']}'"
    else:
        passed_fin001 = amount <= limit
        checked_fin001 = (
            f"₹{amount:,.0f} against the limit of ₹{limit:,.0f} for grade {claim['grade']}"
        )
    checks.append({
        "rule_id": "FIN-001",
        "name": "Meal limit for grade",
        "checked": checked_fin001,
        "passed": passed_fin001,
    })

    # Step 6: FIN-003 — 30-day deadline
    age = (today - expense_date).days                            # ✓ Step 6
    passed_fin003 = age <= rules["max_age_days"]
    checked_fin003 = (
        f"expense date {expense_date}, today {today}, "
        f"{age} day{'s' if age != 1 else ''} old"
    )
    checks.append({
        "rule_id": "FIN-003",
        "name": "Submitted within 30 days",
        "checked": checked_fin003,
        "passed": passed_fin003,
    })

    # Step 7: FIN-008 — duplicate check
    is_duplicate = (normalised_vendor, expense_date) in prior    # ✓ Step 7
    passed_fin008 = not is_duplicate
    checked_fin008 = f"vendor '{normalised_vendor}' on {expense_date}"
    checks.append({
        "rule_id": "FIN-008",
        "name": "Not a duplicate",
        "checked": checked_fin008,
        "passed": passed_fin008,
    })

    # Step 8: priority rules
    if not passed_fin008:                                         # ✓ Step 8
        decision, decided_by = "refused", "FIN-008"
    elif not passed_fin003:
        decision, decided_by = "refused", "FIN-003"
    elif not passed_fin001:
        decision, decided_by = "manager_review", ""
    else:
        decision, decided_by = "approved", "AUTO-001"

    # Step 9: return
    return {"decision": decision, "decided_by": decided_by, "checks": checks}  # ✓ Step 9
