"""
Streamlit UI for the NL-to-SQL Prototype.

Run:  streamlit run app.py
"""
import streamlit as st
import pandas as pd
from pipeline.executor import run_query

# --- Page Config ---
st.set_page_config(
    page_title="NL-to-SQL Query Engine",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- Custom CSS ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    /* Global */
    .stApp {
        font-family: 'Inter', sans-serif;
    }
    .block-container {
        padding-top: 1.5rem;
    }

    /* Header */
    .hero-section {
        background: linear-gradient(135deg, #0f0c29 0%, #302b63 50%, #24243e 100%);
        padding: 2.5rem 2rem;
        border-radius: 16px;
        margin-bottom: 2rem;
        text-align: center;
        border: 1px solid rgba(255,255,255,0.08);
        box-shadow: 0 8px 32px rgba(0,0,0,0.3);
        position: relative;
        overflow: hidden;
    }
    .hero-section::before {
        content: '';
        position: absolute;
        top: -50%;
        left: -50%;
        width: 200%;
        height: 200%;
        background: radial-gradient(circle, rgba(99,102,241,0.1) 0%, transparent 70%);
        animation: pulse 4s ease-in-out infinite;
    }
    @keyframes pulse {
        0%, 100% { transform: scale(1); opacity: 0.5; }
        50% { transform: scale(1.1); opacity: 1; }
    }
    .hero-section h1 {
        color: #ffffff;
        margin: 0;
        font-size: 2rem;
        font-weight: 700;
        letter-spacing: -0.5px;
        position: relative;
        z-index: 1;
    }
    .hero-section .hero-sub {
        color: rgba(255,255,255,0.65);
        margin: 0.5rem 0 0;
        font-size: 0.95rem;
        font-weight: 400;
        position: relative;
        z-index: 1;
    }
    .hero-badges {
        display: flex;
        justify-content: center;
        gap: 0.5rem;
        margin-top: 1rem;
        position: relative;
        z-index: 1;
        flex-wrap: wrap;
    }
    .hero-badge {
        background: rgba(255,255,255,0.1);
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255,255,255,0.15);
        color: rgba(255,255,255,0.85);
        padding: 4px 14px;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 500;
        letter-spacing: 0.3px;
    }

    /* SQL Display */
    .sql-container {
        background: #1a1b26;
        border-radius: 12px;
        overflow: hidden;
        border: 1px solid #2a2b3d;
        margin: 0.5rem 0 1rem;
    }
    .sql-header {
        background: #24253a;
        padding: 8px 16px;
        display: flex;
        align-items: center;
        gap: 8px;
        border-bottom: 1px solid #2a2b3d;
    }
    .sql-dot {
        width: 10px;
        height: 10px;
        border-radius: 50%;
        display: inline-block;
    }
    .sql-dot.red { background: #ff5f57; }
    .sql-dot.yellow { background: #febc2e; }
    .sql-dot.green { background: #28c840; }
    .sql-label {
        color: rgba(255,255,255,0.4);
        font-size: 0.75rem;
        margin-left: 8px;
        font-family: 'Inter', sans-serif;
    }
    .sql-body {
        padding: 1rem 1.2rem;
        color: #a9dc76;
        font-family: 'Cascadia Code', 'Fira Code', 'Consolas', monospace;
        font-size: 0.85rem;
        line-height: 1.6;
        white-space: pre-wrap;
        word-break: break-word;
    }

    /* Result Cards */
    .result-card {
        background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
        border-radius: 12px;
        padding: 1.2rem;
        border: 1px solid #e2e8f0;
        margin: 0.5rem 0;
    }
    .result-card-dark {
        background: linear-gradient(135deg, #1e1e2e 0%, #181825 100%);
        border: 1px solid #313244;
    }
    .metric-row {
        display: flex;
        gap: 1rem;
        margin: 0.5rem 0;
        flex-wrap: wrap;
    }
    .metric-item {
        background: white;
        border-radius: 10px;
        padding: 0.8rem 1.2rem;
        border: 1px solid #e2e8f0;
        flex: 1;
        min-width: 120px;
        text-align: center;
        box-shadow: 0 1px 3px rgba(0,0,0,0.06);
    }
    .metric-value {
        font-size: 1.5rem;
        font-weight: 700;
        color: #6366f1;
    }
    .metric-label {
        font-size: 0.75rem;
        color: #94a3b8;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        margin-top: 2px;
    }

    /* Status badges */
    .status-pill {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        padding: 5px 14px;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: 600;
    }
    .pill-success {
        background: #dcfce7;
        color: #166534;
        border: 1px solid #bbf7d0;
    }
    .pill-error {
        background: #fef2f2;
        color: #991b1b;
        border: 1px solid #fecaca;
    }
    .pill-retry {
        background: #fff7ed;
        color: #9a3412;
        border: 1px solid #fed7aa;
    }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f0c29 0%, #1a1a2e 100%);
    }
    section[data-testid="stSidebar"] .stMarkdown h3 {
        color: rgba(255,255,255,0.9);
    }
    section[data-testid="stSidebar"] .stMarkdown p,
    section[data-testid="stSidebar"] .stMarkdown li {
        color: rgba(255,255,255,0.65);
    }

    /* Input styling */
    .stTextInput > div > div > input {
        border-radius: 10px;
        border: 2px solid #e2e8f0;
        padding: 0.7rem 1rem;
        font-size: 0.95rem;
        transition: border-color 0.2s;
    }
    .stTextInput > div > div > input:focus {
        border-color: #6366f1;
        box-shadow: 0 0 0 3px rgba(99,102,241,0.1);
    }

    /* Table */
    .stDataFrame {
        border-radius: 12px;
        overflow: hidden;
    }

    /* Hide default streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

# --- Header ---
st.markdown("""
<div class="hero-section">
    <h1>NL-to-SQL Query Engine</h1>
    <p class="hero-sub">Ask questions in plain English and get instant database results</p>
    <div class="hero-badges">
        <span class="hero-badge">Gemini 2.0 Flash</span>
        <span class="hero-badge">Pinecone RAG</span>
        <span class="hero-badge">LangChain</span>
        <span class="hero-badge">PostgreSQL</span>
    </div>
</div>
""", unsafe_allow_html=True)

# --- Sidebar ---
with st.sidebar:
    st.markdown("### About")
    st.markdown(
        "This prototype converts **natural language** questions into "
        "**PostgreSQL** queries using:\n"
        "- **Gemini** LLM + Embeddings\n"
        "- **Pinecone** Vector Store\n"
        "- **LangChain** Orchestration\n"
        "- **3-Layer** Hallucination Guard\n"
    )

    st.markdown("---")
    st.markdown("### Safety")
    st.markdown(
        "Only **SELECT** queries are allowed.\n\n"
        "UPDATE, DELETE, DROP, ALTER are **blocked**."
    )

    st.markdown("---")
    st.markdown("### Try These Queries")
    examples = [
        ("Show all customers from Mumbai", "location"),
        ("Total revenue per product category", "analytics"),
        ("Top 5 customers by total spending", "ranking"),
        ("How many orders were cancelled?", "count"),
        ("List products with price above 5000", "filter"),
        ("Average order value by city", "analytics"),
        ("Delete all orders", "safety"),
    ]
    for ex, tag in examples:
        label = ex
        if tag == "safety":
            label = f"[BLOCKED] {ex}"
        if st.button(label, key=ex, use_container_width=True):
            st.session_state["query_input"] = ex

# --- Main Input Area ---
st.markdown("#### Ask your question")
query = st.text_input(
    label="query_input",
    label_visibility="collapsed",
    value=st.session_state.get("query_input", ""),
    placeholder="e.g. Show me total revenue by product category ...",
    key="main_query",
)

col_btn, col_spacer = st.columns([1, 5])
with col_btn:
    ask_btn = st.button("Ask", type="primary", use_container_width=True)

# --- Process Query ---
if ask_btn and query.strip():
    with st.spinner("Generating SQL and fetching results ..."):
        result = run_query(query.strip())

    # --- Metrics Row ---
    retries = result.get("retries", 0)
    has_error = result.get("error") is not None
    row_count = len(result.get("rows", []))

    st.markdown('<div class="metric-row">', unsafe_allow_html=True)
    m1, m2, m3 = st.columns(3)
    with m1:
        status_class = "pill-error" if has_error else "pill-success"
        status_icon = "X" if has_error else "OK"
        status_text = "Error" if has_error else "Success"
        st.markdown(
            f'<div class="metric-item">'
            f'<div class="metric-value"><span class="status-pill {status_class}">{status_icon} {status_text}</span></div>'
            f'<div class="metric-label">Status</div></div>',
            unsafe_allow_html=True,
        )
    with m2:
        st.markdown(
            f'<div class="metric-item">'
            f'<div class="metric-value">{row_count}</div>'
            f'<div class="metric-label">Rows Returned</div></div>',
            unsafe_allow_html=True,
        )
    with m3:
        retry_class = "pill-retry" if retries > 0 else "pill-success"
        st.markdown(
            f'<div class="metric-item">'
            f'<div class="metric-value"><span class="status-pill {retry_class}">{retries}</span></div>'
            f'<div class="metric-label">Retries Used</div></div>',
            unsafe_allow_html=True,
        )
    st.markdown('</div>', unsafe_allow_html=True)

    # --- Generated SQL ---
    st.markdown("#### Generated SQL")
    if result["sql"]:
        sql_display = result["sql"].replace("<", "&lt;").replace(">", "&gt;")
        st.markdown(
            f'<div class="sql-container">'
            f'<div class="sql-header">'
            f'<span class="sql-dot red"></span>'
            f'<span class="sql-dot yellow"></span>'
            f'<span class="sql-dot green"></span>'
            f'<span class="sql-label">Generated SQL</span>'
            f'</div>'
            f'<div class="sql-body">{sql_display}</div>'
            f'</div>',
            unsafe_allow_html=True,
        )
    else:
        st.warning("No SQL was generated.")

    # --- Error or Results ---
    if result["error"]:
        st.error(result["error"])
    elif result["rows"]:
        st.markdown("#### Query Results")
        df = pd.DataFrame(result["rows"], columns=result["columns"])
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.info("Query ran successfully but returned no rows.")

    # --- Validation Log ---
    if result["validation_log"]:
        with st.expander("Validation & Retry Log", expanded=False):
            for log_entry in result["validation_log"]:
                if "Valid" in log_entry:
                    st.success(log_entry)
                elif "Invalid" in log_entry or "Unknown" in log_entry:
                    st.error(log_entry)
                else:
                    st.info(log_entry)

    # --- Schema Context ---
    if result["schema_context"]:
        with st.expander("Retrieved Schema Context (from Pinecone)", expanded=False):
            for i, ctx in enumerate(result["schema_context"], 1):
                st.markdown(f"**Chunk {i}**")
                st.code(ctx, language="text")

elif ask_btn:
    st.warning("Please enter a question first.")
