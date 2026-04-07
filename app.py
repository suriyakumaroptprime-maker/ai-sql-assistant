import streamlit as st
import pandas as pd
from db import connect_db, get_tables, create_table_from_csv
from llm import generate_sql, fix_sql, explain_sql

st.set_page_config(page_title="AI SQL Assistant v4", layout="wide")

if "connected" not in st.session_state:
    st.session_state.connected = False
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# ---------------- CONNECT ----------------
if not st.session_state.connected:
    st.title("🔗 Connect to Neon Database")

    host = st.text_input("Host")
    database = st.text_input("Database")
    user = st.text_input("User")
    password = st.text_input("Password", type="password")

    if st.button("Connect"):
        try:
            conn = connect_db(host, database, user, password)
            st.session_state.conn = conn
            st.session_state.connected = True
            st.success("Connected!")
            st.rerun()
        except Exception as e:
            st.error(e)
    st.stop()

conn = st.session_state.conn
cursor = conn.cursor()

# ---------------- SIDEBAR ----------------
with st.sidebar:
    st.header("📊 Tables")
    tables = get_tables(conn)
    st.write(tables)

    st.header("📂 Upload CSV")
    file = st.file_uploader("Upload CSV")
    if file:
        create_table_from_csv(conn, file)
        st.success("Table created!")

# ---------------- MAIN ----------------
st.title("💬 AI SQL Assistant v4")

for msg in st.session_state.chat_history:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

user_input = st.chat_input("Ask your database...")

if user_input:
    st.session_state.chat_history.append({"role":"user","content":user_input})

    with st.chat_message("assistant"):
        try:
            sql = generate_sql(user_input, st.session_state.chat_history, tables)
            st.code(sql, language="sql")

            try:
                cursor.execute(sql)
            except Exception as e:
                sql = fix_sql(sql, str(e))
                st.code(sql, language="sql")
                cursor.execute(sql)

            data = cursor.fetchall()
            df = pd.DataFrame(data)
            st.dataframe(df)

            if not df.empty:
                st.line_chart(df.select_dtypes(include="number"))

            st.write("### Explanation")
            st.write(explain_sql(sql))

            st.session_state.chat_history.append({"role":"assistant","content":sql})

        except Exception as e:
            st.error(e)
