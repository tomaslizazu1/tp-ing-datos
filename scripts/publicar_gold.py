"""
Materializa la capa gold (calculada por dbt en DuckDB) hacia PostgreSQL,
que es el warehouse de serving consumido por Metabase.

Patrón: leer la tabla gold de DuckDB -> escribirla en PostgreSQL (replace).
"""
import os
import duckdb
import pandas as pd
from sqlalchemy import create_engine

DUCKDB_PATH = os.environ.get("DUCKDB_PATH", "/opt/airflow/dbt/warehouse.duckdb")
PG_URL = os.environ.get(
    "GOLD_PG_URL", "postgresql+psycopg2://airflow:airflow@postgres:5432/gold"
)

def main():
    con = duckdb.connect(DUCKDB_PATH, read_only=True)
    gold = con.sql("SELECT * FROM fct_series_mensual").df()
    con.close()
    engine = create_engine(PG_URL)
    gold.to_sql("fct_series_mensual", engine, if_exists="replace", index=False)
    print(f"Publicadas {len(gold)} filas en gold.fct_series_mensual")

if __name__ == "__main__":
    main()
