"""
Executor — orchestrates the full NL → SQL → Results pipeline.

Flow:
1. Retrieve schema context from Pinecone
2. Generate SQL with Gemini (via LangChain)
3. Safety check (block destructive queries)
4. Validate against schema (hallucination reduction)
5. If validation fails → retry with feedback (up to MAX_RETRIES)
6. Execute validated SQL against PostgreSQL
7. Return results
"""
from schema.retriever import retrieve_schema_context
from pipeline.sql_generator import generate_sql, generate_sql_with_feedback
from pipeline.safety import check_safety
from pipeline.validator import validate_sql
from db.connection import execute_query

MAX_RETRIES = 2


def run_query(question: str) -> dict:
    """
    End-to-end pipeline: natural language question → SQL → results.

    Args:
        question: User's natural language question.

    Returns:
        dict with keys:
            - question (str): Original question
            - schema_context (list[str]): Retrieved schema chunks
            - sql (str): Generated SQL
            - columns (list[str]): Result column names
            - rows (list[tuple]): Result rows
            - error (str|None): Error message if any
            - retries (int): Number of retries used
            - validation_log (list[str]): Log of validation attempts
    """
    result = {
        "question": question,
        "schema_context": [],
        "sql": "",
        "columns": [],
        "rows": [],
        "error": None,
        "retries": 0,
        "validation_log": [],
    }

    # Step 1: Retrieve schema context from Pinecone
    try:
        schema_context = retrieve_schema_context(question, top_k=5)
        result["schema_context"] = schema_context
    except Exception as e:
        result["error"] = f"Failed to retrieve schema context: {e}"
        return result

    # Step 2: Generate SQL
    try:
        sql = generate_sql(question, schema_context)
        result["sql"] = sql
    except Exception as e:
        result["error"] = f"Failed to generate SQL: {e}"
        return result

    # Step 3: Safety check
    is_safe, safety_reason = check_safety(sql)
    if not is_safe:
        result["error"] = f"🚫 Safety Block: {safety_reason}"
        return result

    # Step 4 & 5: Validate + Retry loop
    for attempt in range(MAX_RETRIES + 1):
        is_valid, validation_msg = validate_sql(sql)
        result["validation_log"].append(
            f"Attempt {attempt + 1}: {'✅ Valid' if is_valid else '❌ ' + validation_msg}"
        )

        if is_valid:
            break

        if attempt < MAX_RETRIES:
            # Retry: re-generate SQL with error feedback
            result["retries"] += 1
            try:
                sql = generate_sql_with_feedback(question, schema_context, validation_msg)
                result["sql"] = sql
                # Re-check safety on new SQL
                is_safe, safety_reason = check_safety(sql)
                if not is_safe:
                    result["error"] = f"🚫 Safety Block (retry): {safety_reason}"
                    return result
            except Exception as e:
                result["error"] = f"Failed to re-generate SQL: {e}"
                return result
        else:
            result["error"] = f"❌ Validation failed after {MAX_RETRIES} retries: {validation_msg}"
            return result

    # Step 6: Execute the validated SQL
    db_result = execute_query(sql)
    if db_result["error"]:
        result["error"] = f"Database error: {db_result['error']}"
    else:
        result["columns"] = db_result["columns"]
        result["rows"] = db_result["rows"]

    return result
