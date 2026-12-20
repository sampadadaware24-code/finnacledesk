"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Normalize text to uppercase to catch lowercase variants like e012
    text_upper = text.upper()

    # Find all staff IDs (E followed by 3 digits)
    staff_id_pattern = re.compile(r'\bE\d{3}\b')
    found_ids = staff_id_pattern.findall(text_upper)

    # Check if any found ID is NOT the asker's own
    for found_id in found_ids:
        if found_id != asker_id.upper():
            return {
                "title": "Cannot access other employees' data",
                "reason": f"You can only view your own information. For questions about other employees, please contact the Finance team."
            }

    # No other employee IDs found, or only the asker's own ID
    return None
