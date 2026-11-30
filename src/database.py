import sqlite3
import polars as pl
from pathlib import Path

def import_data(df):
    try:
        df.write_database(
            table_name="BCB_ECONOMIC_PIPELINE_STG",
            connection="sqlite:///phoenix.db",
            if_table_exists="replace"
        )
        print('Dados escritos com sucesso.')
    except Exception as e:
        print(f'Erro ao escrever informações ao banco: {e}')

def execute_query(query):
    sql = Path(query).read_text(encoding="utf-8")
    with sqlite3.connect("phoenix.db") as conn:
        conn.execute("PRAGMA foreign_keys = ON")
        conn.executescript(sql)


