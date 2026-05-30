import pandas as pd
import streamlit as st
import psycopg2

DB_CONFIG = {
    "dbname": "Airport",
    "user": "postgres",
    "password": "123456",
    "host": "localhost",
    "port": "5432"
}

def get_connection():
    return psycopg2.connect(**DB_CONFIG)


def run_query(sql, params=None):
    with get_connection() as conn:
        with conn.cursor() as cur:
            try:
                cur.execute(sql, params)
                if cur.description:
                    colnames = [desc[0] for desc in cur.description]
                    return pd.DataFrame(cur.fetchall(), columns=colnames)
                return None
            except Exception as e:
                st.error(f"Ошибка чтения данных: {e}")
                return None

def execute_dml(sql, params=None):
    with get_connection() as conn:
        with conn.cursor() as cur:
            try:
                cur.execute(sql, params)
                conn.commit()
                return True
            except Exception as e:
                st.error(f"Ограничение целостности нарушено: {e}")
                return False