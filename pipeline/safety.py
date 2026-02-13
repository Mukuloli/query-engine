"""
Safety filter — blocks any SQL that attempts to mutate the database.
"""
import re

# Patterns that indicate a write / destructive operation
_UNSAFE_PATTERNS = [
    r"\bUPDATE\b",
    r"\bDELETE\b",
    r"\bDROP\b",
    r"\bALTER\b",
    r"\bINSERT\b",
    r"\bTRUNCATE\b",
    r"\bCREATE\b",
    r"\bGRANT\b",
    r"\bREVOKE\b",
    r"\bEXEC\b",
    r"\bEXECUTE\b",
    r"--",           # SQL comment (potential injection)
    r"/\*",          # block comment start
]


def check_safety(sql: str) -> tuple[bool, str]:
    """
    Check whether the SQL is safe to execute (read-only SELECT).

    Returns:
        (is_safe, reason)
        - is_safe=True  → OK to execute
        - is_safe=False → blocked, reason explains why
    """
    if not sql or not sql.strip():
        return False, "Empty SQL query."

    upper_sql = sql.upper().strip()

    # Must start with SELECT or WITH (for CTEs)
    if not (upper_sql.startswith("SELECT") or upper_sql.startswith("WITH")):
        return False, "Only SELECT queries are allowed. Your query does not start with SELECT or WITH."

    # Scan for any unsafe pattern
    for pattern in _UNSAFE_PATTERNS:
        if re.search(pattern, upper_sql):
            keyword = pattern.replace(r"\b", "").replace("\\", "")
            return False, f"Blocked: query contains unsafe keyword '{keyword}'."

    return True, "Query is safe."
