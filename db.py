import psycopg2
import pandas as pd

def connect_db(host, database, user, password):
    return psycopg2.connect(host=host,database=database,user=user,password=password)

def get_tables(conn):
    cur = conn.cursor()
    cur.execute("SELECT table_name FROM information_schema.tables WHERE table_schema='public'")
    return [t[0] for t in cur.fetchall()]

def create_table_from_csv(conn, file):
    df = pd.read_csv(file)
    table_name = file.name.split('.')[0]

    cur = conn.cursor()
    cols = ", ".join([f"{col} TEXT" for col in df.columns])
    cur.execute(f"CREATE TABLE IF NOT EXISTS {table_name} ({cols})")

    for _, row in df.iterrows():
        values = "', '".join(map(str, row.values))
        cur.execute(f"INSERT INTO {table_name} VALUES ('{values}')")

    conn.commit()
