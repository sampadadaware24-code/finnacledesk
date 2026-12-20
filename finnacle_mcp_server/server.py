"""FinnacleDesk's MCP server, built with FastMCP.

Each @mcp.tool() function becomes a tool the AI model can ask for. The model sees
the tool's name, its description (the docstring) and its inputs (the parameters),
so write the description for the model: what the tool returns, and in what format.
"""

import json
import logging
from typing import Annotated

from dotenv import load_dotenv
from mcp.server.fastmcp import Context, FastMCP
from pydantic import BaseModel, Field

import handbook_search

load_dotenv()  # this server runs in its own process, so it loads .env itself
logger = logging.getLogger(__name__)

mcp = FastMCP("finnacle")


def asker_id_from(ctx: Context) -> str | None:
    """Who is asking. The desk puts it in the request's _meta; the model never sees it.

    _meta is an object, not a dictionary, so read it with getattr().
    """
    return getattr(ctx.request_context.meta, "asker_id", None)


class SearchHandbookInput(BaseModel):
    """The checked input of search_handbook."""
    question: str = Field(min_length=1, max_length=500)


@mcp.tool()
def search_handbook(
    question: Annotated[str, Field(min_length=1, max_length=500,
                                   description="The Finance policy question, as plain text of 1 to 500 characters.")],
    ctx: Context,
) -> str:
    """Search the FinWorks Finance Policy handbook.

    Input: question, plain text of 1 to 500 characters, for example "What is the meal limit for Grade 3?".
    Returns: a JSON list of up to 5 passages, best match first. Each passage has rule_id
    (for example FIN-001), title, text, source, and score (0 to 1). Cite rule IDs only from these passages.
    """
    logger.info("search_handbook called by %s", asker_id_from(ctx))
    checked = SearchHandbookInput(question=question)
    return json.dumps(handbook_search.search(checked.question), ensure_ascii=False)


# Module 3a: get_my_expense_claims tool

class GetMyExpenseClaimsInput(BaseModel):
    """The checked input of get_my_expense_claims (empty: no arguments accepted)."""
    pass


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get the calling employee's expense claims from the FinWorks system.

    Input: none (this tool takes no arguments).
    Returns: a JSON list of the calling employee's expense claims, newest first (by expense_date).
    Each claim has 9 fields:
    - claim_id (string, e.g., "EXP-0033")
    - employee_id (string, e.g., "E017")
    - expense_date (string, YYYY-MM-DD format, e.g., "2026-12-07")
    - vendor (string, e.g., "The Bay Leaf")
    - category (string, e.g., "meal", "local_conveyance", "client_entertainment")
    - amount (number, in rupees, e.g., 4200)
    - status (string, "pending" or "approved")
    - decided_by (string, approver ID or empty)
    - submitted_on (string, YYYY-MM-DD format)

    Only the calling employee's claims are returned; this tool cannot access other employees' data.
    """
    import csv
    from pathlib import Path

    # Validate empty input (following search_handbook pattern)
    checked = GetMyExpenseClaimsInput()

    # Get the asker's employee ID from request metadata
    asker_id = asker_id_from(ctx)
    if asker_id is None:
        raise ValueError("No asker ID provided in request metadata")

    logger.info("get_my_expense_claims called by %s", asker_id)

    # Read expense claims from CSV
    csv_path = Path(__file__).parent.parent / "data" / "expense_claims.csv"
    with open(csv_path, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        # Filter to only the asker's claims
        my_claims = [row for row in reader if row["employee_id"] == asker_id]

    # Sort by expense_date descending (newest first)
    my_claims.sort(key=lambda c: c["expense_date"], reverse=True)

    # Convert amount from string to number
    for claim in my_claims:
        claim["amount"] = int(claim["amount"])

    # Return as JSON
    return json.dumps(my_claims, ensure_ascii=False)
