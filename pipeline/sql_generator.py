"""
SQL Generator — uses LangChain + Gemini to convert natural language to SQL,
grounded by schema context retrieved from Pinecone.
"""
import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate

load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

# Gemini model for SQL generation
LLM = ChatGoogleGenerativeAI(
    model="gemini-2.0-flash",
    google_api_key=GOOGLE_API_KEY,
    temperature=0.0,  # deterministic for SQL accuracy
)

# Prompt template — strictly instructs the LLM
SQL_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """You are an expert PostgreSQL query generator.

RULES — follow them strictly:
1. Generate ONLY a single valid PostgreSQL SELECT query.
2. Use ONLY the tables and columns described in the SCHEMA CONTEXT below.
3. Do NOT invent table or column names that are not in the schema context.
4. Always use proper JOIN conditions as described in the schema.
5. Never use UPDATE, DELETE, DROP, ALTER, INSERT, TRUNCATE, or any DDL/DML.
6. If the question cannot be answered with the given schema, respond with:
   SELECT 'Question cannot be answered with the available schema.' AS message;
7. Return ONLY the SQL query, nothing else — no explanation, no markdown fences.

SCHEMA CONTEXT:
{schema_context}

ALLOWED TABLES: customers, products, orders, order_items
ALLOWED COLUMNS:
  customers: id, name, phone, city
  products: id, name, category, price
  orders: id, customer_id, order_date, status
  order_items: id, order_id, product_id, quantity, unit_price

JOIN RULES:
  orders.customer_id = customers.id
  order_items.order_id = orders.id
  order_items.product_id = products.id

Revenue formula: SUM(order_items.quantity * order_items.unit_price)
"""),
    ("human", "{question}"),
])


def generate_sql(question: str, schema_context: list[str]) -> str:
    """
    Generate a SQL query from a natural language question.

    Args:
        question:       The user's natural language question.
        schema_context: Retrieved schema context strings from Pinecone.

    Returns:
        Generated SQL string.
    """
    context_str = "\n\n".join(schema_context) if schema_context else "No schema context available."

    chain = SQL_PROMPT | LLM
    response = chain.invoke({
        "question": question,
        "schema_context": context_str,
    })

    sql = response.content.strip()

    # Strip markdown code fences if the LLM adds them
    if sql.startswith("```"):
        lines = sql.split("\n")
        lines = [l for l in lines if not l.strip().startswith("```")]
        sql = "\n".join(lines).strip()

    return sql


def generate_sql_with_feedback(question: str, schema_context: list[str], error_feedback: str) -> str:
    """
    Re-generate SQL with validation error feedback (retry mechanism).

    Args:
        question:        Original natural language question.
        schema_context:  Schema context from Pinecone.
        error_feedback:  Description of what was wrong with the previous SQL.

    Returns:
        Corrected SQL string.
    """
    enhanced_question = (
        f"{question}\n\n"
        f"IMPORTANT: Your previous SQL attempt had this error:\n"
        f"{error_feedback}\n"
        f"Please fix the SQL and try again. Use ONLY the allowed tables and columns."
    )
    return generate_sql(enhanced_question, schema_context)
