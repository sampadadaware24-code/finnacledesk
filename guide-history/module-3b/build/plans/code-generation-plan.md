# Code Generation Plan: Module 3a

## Verification: Empty Pydantic Model Compatibility

Before implementation, I verified that an empty Pydantic BaseModel produces the correct schema:
```python
class EmptyInput(BaseModel):
    pass
```

This generates a schema with `"properties": {}`, which is falsy and satisfies the test `assert not schema.get("properties")`. The model accepts no arguments, giving the AI no way to specify an employee ID.

## Step 1: Add imports
- [ ] Import `csv` from standard library (for reading CSV files)
- [ ] Import `Path` from `pathlib` (for constructing file paths)
- [ ] Verify existing imports: `json`, `logging`, `BaseModel`, `Field`, `Context`, `FastMCP` are already present

## Step 2: Define the empty input model
- [ ] Create `GetMyExpenseClaimsInput(BaseModel)` with no field definitions (empty class body with `pass`)
- [ ] Place it after `SearchHandbookInput` and before the tool function
- [ ] Add a docstring: "The checked input of get_my_expense_claims (empty: no arguments accepted)."
- [ ] This model documents the intent and provides a validation mechanism if needed

## Step 3: Write the tool function signature
- [ ] Decorator: `@mcp.tool()`
- [ ] Function name: `get_my_expense_claims`
- [ ] Parameters: `ctx: Context` only (no other parameters)
  - **Critical:** Context is injected by FastMCP and does NOT appear in the input schema
  - With zero non-Context parameters, FastMCP generates an empty input schema
- [ ] Return type annotation: `-> str` (returns JSON string)

## Step 4: Write the comprehensive docstring for the AI
- [ ] Line 1: "Get the calling employee's expense claims from the FinWorks system."
- [ ] Line 2: Blank line
- [ ] Line 3: "Input: none (this tool takes no arguments)."
- [ ] Line 4: "Returns: a JSON list of the calling employee's expense claims, newest first (by expense_date)."
- [ ] Line 5-13: "Each claim has 9 fields:" then list each field with its format:
  - `claim_id` (string, e.g., "EXP-0033")
  - `employee_id` (string, e.g., "E017")
  - `expense_date` (string, YYYY-MM-DD format, e.g., "2026-12-07")
  - `vendor` (string, e.g., "The Bay Leaf")
  - `category` (string, e.g., "meal", "local_conveyance", "client_entertainment")
  - `amount` (number, in rupees, e.g., 4200)
  - `status` (string, "pending" or "approved")
  - `decided_by` (string, approver ID or empty)
  - `submitted_on` (string, YYYY-MM-DD format)
- [ ] Final line: "Only the calling employee's claims are returned; this tool cannot access other employees' data."

## Step 5: Validate empty input and get the asker
- [ ] Optionally validate empty input: `checked = GetMyExpenseClaimsInput()` (instantiate with no arguments)
  - This ensures the model is used and validates that no unexpected fields were passed
  - Following the pattern of `search_handbook` which validates: `checked = SearchHandbookInput(question=question)`
  - For our case: `checked = GetMyExpenseClaimsInput()` with no arguments
- [ ] Call `asker_id = asker_id_from(ctx)`
- [ ] Check `if asker_id is None:`
- [ ] If None, raise `ValueError("No asker ID provided in request metadata")`

## Step 6: Log the tool call
- [ ] `logger.info("get_my_expense_claims called by %s", asker_id)`
- [ ] This logs to stderr, not stdout, preserving the MCP protocol

## Step 7: Read and filter the CSV
- [ ] Construct CSV path: `csv_path = Path(__file__).parent.parent / "data" / "expense_claims.csv"`
  - Explanation: `__file__` is `finnacle_mcp_server/server.py`, so `.parent` is `finnacle_mcp_server/`, and `.parent` again is the project root
- [ ] Open and read CSV: `with open(csv_path, encoding="utf-8") as f:`
- [ ] Create reader: `reader = csv.DictReader(f)`
- [ ] Filter to asker's claims: `my_claims = [row for row in reader if row["employee_id"] == asker_id]`

## Step 8: Sort by expense_date descending
- [ ] Sort: `my_claims.sort(key=lambda c: c["expense_date"], reverse=True)`
- [ ] This sorts newest first (2026-12-07 before 2026-11-20)

## Step 9: Convert amount to number
- [ ] Loop through claims: `for claim in my_claims:`
- [ ] Convert amount: `claim["amount"] = int(claim["amount"])`
- [ ] This ensures amount is a number, not a string, in the JSON output

## Step 10: Return JSON
- [ ] Return: `return json.dumps(my_claims, ensure_ascii=False)`
- [ ] `ensure_ascii=False` preserves Unicode characters in vendor names

## Step 11: Run unit tests
- [ ] Execute `uv run pytest tests/test_module3a.py -v`
- [ ] Verify all 7 tests pass
- [ ] If any test fails, debug and fix before proceeding

## Step 12: Run integration tests
- [ ] Execute `uv run tools_check.py --as E017`
- [ ] Verify output lists EXP-0033 only
- [ ] Execute `uv run tools_check.py --as E012`
- [ ] Verify output lists EXP-0031 and EXP-0027 only
- [ ] Check the order: EXP-0031 (2026-12-02) before EXP-0027 (2026-11-20)

## Step 13: Run style check
- [ ] Execute `uv run check.py`
- [ ] Verify every line passes
- [ ] Fix any style issues if needed

## Implementation Notes

**Important design decisions resolved:**

1. **Empty input schema:** FastMCP generates the input schema from function parameters, EXCLUDING Context (which is injected). With only `ctx: Context` as the parameter, FastMCP produces an empty input schema with no properties, satisfying `assert not schema.get("properties")`.

2. **Empty Pydantic model usage:** Following the existing `search_handbook` pattern which validates inputs with `checked = SearchHandbookInput(question=question)`, we define `GetMyExpenseClaimsInput(BaseModel)` as an empty class and instantiate it with `checked = GetMyExpenseClaimsInput()` inside the function. This:
   - Documents that the tool accepts no inputs
   - Provides a validation point (Pydantic will reject any unexpected fields)
   - Follows the established pattern in the codebase
   - Genuinely uses the empty model as required

3. **Context injection:** `ctx: Context` is a special parameter recognized by FastMCP. It's injected by the framework and never exposed to the AI model, ensuring the model cannot supply employee_id or any other argument.

4. **CSV path construction:** `Path(__file__).parent.parent / "data" / "expense_claims.csv"` works because `__file__` is `finnacle_mcp_server/server.py`, so `.parent` gives `finnacle_mcp_server/`, and `.parent.parent` gives the project root where `data/` lives.

5. **Amount conversion:** Converting `claim["amount"]` from string to int ensures the JSON output has numbers, not strings, for arithmetic operations the AI might need.
