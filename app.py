import pandas as pd
import streamlit as st

from src.db import run_query
from src.text_to_sql import generate_sql
from src.validator import validate_sql

st.set_page_config(page_title="AskMyData", page_icon="📊", layout="wide")
st.title("📊 AskMyData: AI Analytics Assistant")
st.caption("Ask a business question in plain English. Data: sales_db.sales and hr_analytics.hr_clean")

EXAMPLES = [
    "Total sales by region in 2024",
    "Top 5 states by total profit",
    "Attrition rate by department",
    "What is the average monthly income by job role?",
]

with st.sidebar:
    st.header("Try an example")
    for ex in EXAMPLES:
        if st.button(ex):
            st.session_state["question"] = ex

question = st.text_input("Your question", key="question")

if st.button("Ask", type="primary") and question.strip():
    with st.spinner("Generating SQL..."):
        try:
            sql = generate_sql(question)
        except Exception as e:
            st.error(f"Could not generate SQL: {str(e)[:200]}")
            st.stop()

    st.subheader("Generated SQL")
    st.code(sql, language="sql")

    try:
        safe_sql = validate_sql(sql)
        columns, rows = run_query(safe_sql, max_rows=1000)
    except Exception as e:
        st.error(f"Query blocked or failed: {str(e)[:200]}")
        st.stop()

    df = pd.DataFrame(rows, columns=columns)
    for col in df.columns:
        try:
            df[col] = pd.to_numeric(df[col])
        except (ValueError, TypeError):
            pass
    st.subheader(f"Result ({len(df)} rows)")
    st.dataframe(df, use_container_width=True)

    if len(df.columns) == 2 and pd.api.types.is_numeric_dtype(df.iloc[:, 1]) and len(df) > 1:
        st.bar_chart(df.set_index(df.columns[0]))