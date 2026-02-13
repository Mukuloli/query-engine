"""
Hallucination-Reduction & Accuracy Layer

Three explicit strategies:
1. Schema Validation  - parse SQL and ensure all tables/columns exist in the known schema.
2. Join Enforcement   - verify multi-table queries use correct FK relationships.
3. Retry with Feedback - if validation fails, feed the error back to the LLM (up to MAX_RETRIES).

This module is the core accuracy-improvement layer of the system.
"""
import re
import sqlparse
from schema.schema_metadata import ALLOWED_TABLES, ALLOWED_BARE_COLUMNS, VALID_JOINS


def _strip_string_literals(sql: str) -> str:
    """Remove all string literals from SQL to avoid parsing their content."""
    return re.sub(r"'[^']*'|\"[^\"]*\"", "'__STR__'", sql)


def _extract_table_aliases(sql: str) -> dict[str, str]:
    """
    Extract table aliases from SQL.
    Returns dict: alias -> table_name (e.g. {'c': 'customers', 'o': 'orders'})
    """
    aliases = {}
    cleaned = _strip_string_literals(sql)

    # Match: FROM/JOIN table_name alias  or  FROM/JOIN table_name AS alias
    pattern = r'(?:FROM|JOIN)\s+([a-zA-Z_]\w*)\s+(?:AS\s+)?([a-zA-Z_]\w*)'
    for match in re.finditer(pattern, cleaned, re.IGNORECASE):
        table = match.group(1).lower()
        alias = match.group(2).lower()
        # Make sure the alias isn't a SQL keyword
        skip = {'on', 'where', 'inner', 'left', 'right', 'outer', 'cross',
                'join', 'group', 'order', 'having', 'limit', 'set', 'and',
                'or', 'natural', 'full'}
        if alias not in skip and table in ALLOWED_TABLES:
            aliases[alias] = table

    return aliases


def _extract_column_aliases(sql: str) -> set[str]:
    """
    Extract column aliases defined with AS keyword.
    e.g. SUM(x) AS total_spending -> 'total_spending'
    """
    cleaned = _strip_string_literals(sql)
    aliases = set()
    # Match: AS alias_name
    pattern = r'\bAS\s+([a-zA-Z_]\w*)'
    for match in re.finditer(pattern, cleaned, re.IGNORECASE):
        aliases.add(match.group(1).lower())
    return aliases


def _extract_tables(sql: str) -> set[str]:
    """Extract table names from a SQL query."""
    tables = set()
    cleaned = _strip_string_literals(sql)
    parsed = sqlparse.parse(cleaned)
    if not parsed:
        return tables

    # Use regex to find FROM / JOIN table references
    pattern = r'(?:FROM|JOIN)\s+([a-zA-Z_][a-zA-Z0-9_]*)'
    for match in re.finditer(pattern, cleaned, re.IGNORECASE):
        tables.add(match.group(1).lower())

    return tables


def _extract_columns(sql: str, table_aliases: dict, column_aliases: set) -> set[str]:
    """
    Extract column names referenced in SQL, excluding:
    - table aliases (c, o, oi, p, etc.)
    - column aliases (total_spending, total_revenue, etc.)
    - SQL keywords and function names
    """
    columns = set()
    cleaned = _strip_string_literals(sql)

    # Match qualified table.column or alias.column patterns
    qualified = re.findall(r'([a-zA-Z_]\w*)\.([a-zA-Z_]\w*)', cleaned)
    for prefix, col in qualified:
        prefix_lower = prefix.lower()
        col_lower = col.lower()
        # Accept if prefix is a known table or a known alias
        if prefix_lower in ALLOWED_TABLES or prefix_lower in table_aliases:
            columns.add(col_lower)

    return columns


def validate_sql(sql: str) -> tuple[bool, str]:
    """
    Validate generated SQL against the known schema.

    Strategy 1: Schema Validation
    - Check that all referenced tables exist in ALLOWED_TABLES.
    - Check that qualified columns (table.column) reference valid columns.

    Strategy 2: Join Enforcement
    - If multiple tables are used, verify at least one valid join exists.

    Returns:
        (is_valid, error_message)
        - is_valid=True  -> SQL passes validation
        - is_valid=False -> error_message describes the problem
    """
    if not sql or not sql.strip():
        return False, "Empty SQL."

    # --- Extract metadata ---
    tables = _extract_tables(sql)
    table_aliases = _extract_table_aliases(sql)
    column_aliases = _extract_column_aliases(sql)

    # --- Strategy 1: Table validation ---
    unknown_tables = tables - ALLOWED_TABLES
    if unknown_tables:
        return False, (
            f"Unknown table(s): {', '.join(sorted(unknown_tables))}. "
            f"Allowed tables: {', '.join(sorted(ALLOWED_TABLES))}"
        )

    # If no tables are referenced (e.g. SELECT 'message' AS ...), skip further checks
    if not tables:
        return True, "SQL is valid (no table references)."

    # --- Strategy 1: Column validation (qualified columns only) ---
    columns = _extract_columns(sql, table_aliases, column_aliases)
    unknown_columns = columns - ALLOWED_BARE_COLUMNS
    if unknown_columns:
        return False, (
            f"Unknown column(s): {', '.join(sorted(unknown_columns))}. "
            f"These columns do not exist in the schema."
        )

    # --- Strategy 2: Join enforcement ---
    if len(tables) > 1:
        has_valid_join = False
        sql_lower = sql.lower()

        # Also resolve aliases to table names for join checking
        all_real_tables = set()
        for t in tables:
            all_real_tables.add(t)
        for alias, real_table in table_aliases.items():
            all_real_tables.add(real_table)

        for (t1, t2), (col1, col2) in VALID_JOINS.items():
            if t1 in all_real_tables and t2 in all_real_tables:
                # Check direct join condition
                cond1 = f"{col1} = {col2}".lower()
                cond2 = f"{col2} = {col1}".lower()
                if cond1 in sql_lower or cond2 in sql_lower:
                    has_valid_join = True
                    break

                # Also check with aliases (e.g. o.customer_id = c.id)
                for a1, rt1 in table_aliases.items():
                    for a2, rt2 in table_aliases.items():
                        if rt1 == t1 and rt2 == t2:
                            ac1 = col1.replace(t1, a1)
                            ac2 = col2.replace(t2, a2)
                            if f"{ac1} = {ac2}".lower() in sql_lower or f"{ac2} = {ac1}".lower() in sql_lower:
                                has_valid_join = True
                                break
                    if has_valid_join:
                        break
                if has_valid_join:
                    break

        if not has_valid_join:
            return False, (
                f"Multi-table query uses tables {', '.join(sorted(all_real_tables))} "
                f"but no valid JOIN condition was found. "
                f"Required joins: orders.customer_id = customers.id, "
                f"order_items.order_id = orders.id, "
                f"order_items.product_id = products.id"
            )

    return True, "SQL is valid."
