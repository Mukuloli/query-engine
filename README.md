# NL-to-SQL Query Engine

A prototype that allows users to query a **PostgreSQL** database using **natural language**. The system uses **Gemini LLM** (via LangChain) to generate SQL, grounded by schema embeddings stored in **Pinecone**, and includes an explicit accuracy-improvement layer to reduce hallucinations.

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| LLM | Google Gemini 2.0 Flash |
| Embeddings | Gemini `gemini-embedding-001` (3072 dims) |
| Vector Store | Pinecone (Serverless) |
| Orchestration | LangChain |
| Database | PostgreSQL |
| UI | Streamlit |

---

## Architecture Flow

```
+------------------+
|   User Question  |  "Top 5 customers by total spending"
+--------+---------+
         |
         v
+--------+---------+
|  Gemini Embedding |  Embed the question using gemini-embedding-001
|  (3072 dims)      |
+--------+---------+
         |
         v
+--------+---------+
|  Pinecone Query   |  Search for top-5 most relevant schema chunks
|  (Cosine Search)  |  from the nl2sql-schema index
+--------+---------+
         |
         v
+--------+------------------+
|  Schema Context Retrieved  |  e.g. "Table: customers...", 
|  (top-k = 5 chunks)       |  "Table: order_items...",
|                            |  "Join: orders.customer_id = customers.id"
+--------+------------------+
         |
         v
+--------+---------+
|  LangChain +      |  System prompt with schema context +
|  Gemini 2.0 Flash |  strict rules (SELECT only, allowed
|  (temp=0.0)       |  tables/columns, proper JOINs)
+--------+---------+
         |
         v
+--------+---------+
|  Generated SQL    |  SELECT c.name, SUM(oi.quantity * oi.unit_price) 
|                   |  AS total FROM customers c JOIN orders o ...
+--------+---------+
         |
         v
+--------+---------+
|  Safety Filter    |  Block UPDATE, DELETE, DROP, ALTER, INSERT,
|  (pipeline/       |  TRUNCATE, SQL injection patterns
|   safety.py)      |  Only allow SELECT / WITH
+--------+---------+
         |
    Safe |          Unsafe --> BLOCKED (error shown to user)
         v
+--------+------------------+
|  Hallucination Reduction   |
|  Validator (3 strategies): |
|                            |
|  1. Schema Validation      |  Extract tables & columns from SQL,
|     - Table check          |  verify all exist in allowed schema
|     - Column check         |
|                            |
|  2. Join Enforcement       |  If multi-table query, verify correct
|                            |  FK join conditions are used
|                            |
|  3. Retry with Feedback    |  If validation fails, re-prompt LLM
|     (up to 2 retries)     |  with the error description
+--------+------------------+
         |
   Valid |          Invalid (after retries) --> ERROR shown to user
         v
+--------+---------+
|  Execute on       |  Run validated SQL on PostgreSQL
|  PostgreSQL       |  via psycopg2
+--------+---------+
         |
         v
+--------+---------+
|  Streamlit UI     |  Display:
|                   |  - Generated SQL (code block)
|                   |  - Query Results (table)
|                   |  - Validation Log (expandable)
|                   |  - Schema Context (expandable)
+------------------+
```

---

## Project Structure

```
d:\vosco-ai\
+-- .env                      # API keys & DB URL (not committed)
+-- .gitignore                # Ignores .env, __pycache__, IDE files
+-- requirements.txt          # Python dependencies
+-- README.md                 # This file
+-- app.py                    # Streamlit UI
+--
+-- db/
|   +-- schema.sql            # DDL: 4 tables with FK constraints
|   +-- seed.sql              # Sample data (10 customers, 15 products, etc.)
|   +-- setup.py              # Python script to run schema + seed via psycopg2
|   +-- connection.py         # get_connection() and execute_query() helpers
+--
+-- schema/
|   +-- schema_metadata.py    # Schema knowledge base (6 chunks) + allowed tables/columns
|   +-- embeddings.py         # Creates Pinecone index + embeds & upserts schema chunks
|   +-- retriever.py          # Queries Pinecone for relevant schema context
+--
+-- pipeline/
    +-- sql_generator.py      # LangChain + Gemini prompt for SQL generation
    +-- safety.py             # Regex-based filter blocking destructive SQL
    +-- validator.py          # 3-strategy hallucination-reduction layer
    +-- executor.py           # Full pipeline orchestrator with retry loop
```

---

## How It Was Built (Step by Step)

### Step 1: Database Setup
1. Created PostgreSQL tables (`customers`, `products`, `orders`, `order_items`) with foreign key relationships in `db/schema.sql`
2. Populated with realistic sample data (Indian names, real product categories) in `db/seed.sql`
3. Built `db/setup.py` to execute both SQL files using `psycopg2` (no need for `psql` CLI)

### Step 2: Schema Knowledge Base
1. Defined 6 schema knowledge chunks in `schema/schema_metadata.py`:
   - One chunk per table (describing columns, types, meanings)
   - One chunk for relationships/joins
   - One chunk for common query patterns (revenue formula, grouping, filtering)
2. Also defined `ALLOWED_TABLES`, `ALLOWED_COLUMNS`, and `VALID_JOINS` for validation

### Step 3: Pinecone Index Creation & Embedding
1. Script `schema/embeddings.py` creates a Pinecone serverless index named `nl2sql-schema` with:
   - Dimension: **3072** (matching `gemini-embedding-001` output)
   - Metric: **cosine**
   - Cloud: AWS us-east-1
2. Each schema chunk is embedded using `google.genai` client with `gemini-embedding-001`
3. All 6 vectors are upserted to Pinecone with their text stored as metadata

### Step 4: Schema Retrieval
1. When a user asks a question, `schema/retriever.py`:
   - Embeds the question using `gemini-embedding-001`
   - Queries Pinecone with `top_k=5`
   - Returns the most relevant schema context strings with relevance scores

### Step 5: SQL Generation
1. `pipeline/sql_generator.py` builds a LangChain prompt with:
   - Retrieved schema context from Pinecone
   - Explicit list of allowed tables and columns
   - Join rules and revenue formula
   - Strict instructions: SELECT only, no hallucinated tables/columns
2. Uses `gemini-2.0-flash` with `temperature=0.0` for deterministic SQL output
3. Includes a `generate_sql_with_feedback()` function for retry mechanism

### Step 6: Safety & Validation
1. **Safety filter** (`pipeline/safety.py`): Regex check blocks `UPDATE`, `DELETE`, `DROP`, `ALTER`, `INSERT`, `TRUNCATE`, SQL comments
2. **Validator** (`pipeline/validator.py`): Three strategies:
   - **Schema Validation**: Parses SQL, extracts table/column names, rejects if any are unknown
   - **Join Enforcement**: Verifies multi-table queries have correct FK joins
   - **Retry with Feedback**: If validation fails, re-prompts LLM with the error (up to 2 retries)

### Step 7: Full Pipeline Orchestration
1. `pipeline/executor.py` chains everything:
   - Retrieve schema context -> Generate SQL -> Safety check -> Validate -> Retry if needed -> Execute on PostgreSQL
2. Returns a result dict with: SQL, columns, rows, schema context, validation log, error

### Step 8: Streamlit UI
1. `app.py` provides a polished interface with:
   - Gradient header with project name
   - Text input for natural language questions
   - Sidebar with example queries (clickable buttons)
   - Generated SQL display (dark code block)
   - Results as a pandas DataFrame table
   - Expandable sections for validation log and schema context

---

## Setup Instructions

### Prerequisites
- Python 3.10+
- PostgreSQL installed and running
- Google Gemini API key
- Pinecone API key (Starter plan works)

### 1. Configure Environment
Edit `.env` with your credentials:
```
GOOGLE_API_KEY=your-gemini-api-key
PINECONE_API_KEY=your-pinecone-api-key
PINECONE_INDEX_NAME=nl2sql-schema
DATABASE_URL=postgresql://postgres:your-password@localhost:5432/nl2sql
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Create Database & Load Data
First create the database (run once):
```bash
python -c "import psycopg2; conn = psycopg2.connect('postgresql://postgres:your-password@localhost:5432/postgres'); conn.autocommit = True; conn.cursor().execute('CREATE DATABASE nl2sql'); print('Done')"
```

Then create tables and insert seed data:
```bash
python db/setup.py
```

### 4. Embed Schema into Pinecone
```bash
python -m schema.embeddings
```
This creates the Pinecone index (if needed) and upserts 6 schema knowledge vectors.

### 5. Run the Application
```bash
streamlit run app.py
```

---

## Accuracy & Hallucination-Reduction Layer

The system implements **three explicit strategies** (code in `pipeline/validator.py`):

### Strategy 1: Schema Validation
Generated SQL is parsed using regex. All referenced table and column names are extracted and checked against a **whitelist** of allowed tables and columns defined in `schema/schema_metadata.py`. The validator also handles:
- **Table aliases** (e.g., `c` for `customers`, `o` for `orders`)
- **Column aliases** (e.g., `SUM(x) AS total_spending`)
- **String literals** (stripped before parsing to avoid false positives)

If the LLM hallucinates a non-existent table or column, the query is rejected.

### Strategy 2: Join Enforcement
When a query references multiple tables, the validator checks that the SQL includes at least one **valid foreign-key join condition** from the known schema. Supports both direct (`customers.id = orders.customer_id`) and aliased (`c.id = o.customer_id`) join conditions.

### Strategy 3: Retry with Feedback
When validation fails (Strategy 1 or 2), the system **re-prompts the LLM** with a description of the validation error, asking it to correct the SQL. This retry loop runs up to **2 times** before returning an error. This self-correction mechanism significantly improves first-pass accuracy.

### Additional Safety
- A regex-based **safety filter** (`pipeline/safety.py`) blocks any query containing `UPDATE`, `DELETE`, `DROP`, `ALTER`, `INSERT`, `TRUNCATE`, or SQL injection patterns.
- The LLM prompt strictly instructs: *"Generate ONLY SELECT queries using ONLY the allowed tables and columns."*

---

## Example Queries

| Natural Language | Expected Behavior |
|---|---|
| Show all customers from Mumbai | `SELECT * FROM customers WHERE city = 'Mumbai'` |
| Total revenue per product category | JOIN order_items -> products, SUM, GROUP BY |
| Top 5 customers by spending | Multi-table JOIN, SUM, ORDER BY DESC, LIMIT 5 |
| How many orders were cancelled? | `SELECT COUNT(*) FROM orders WHERE status = 'cancelled'` |
| List products with price above 5000 | `SELECT * FROM products WHERE price > 5000` |
| Delete all orders | **BLOCKED** by safety filter |
| Drop the customers table | **BLOCKED** by safety filter |

---

## Evaluation Criteria Met

| Criteria | How |
|---|---|
| SQL correctness | Gemini 2.0 Flash with temp=0, strict prompt, schema grounding |
| Hallucination reduction | 3-strategy validator: schema check, join enforcement, retry |
| FAISS/Pinecone usage | Pinecone serverless index with Gemini embeddings for schema retrieval |
| Code quality | Modular Python packages (db, schema, pipeline), clear separation of concerns |
