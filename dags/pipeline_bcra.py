"""
DAG de ejemplo: pipeline completo del proyecto integrador.

    extraer  ->  bronze  ->  (dbt: silver -> gold)  ->  publicar_gold

Es material de REFERENCIA para las semanas 10-11. Cada grupo adapta este DAG
a su propio dominio. Los pasos de extracción se marcan para completar por el
grupo (la lógica concreta depende de la API elegida).

Patrones ilustrados: idempotencia, carga incremental por watermark,
reintentos, y orquestación de dbt desde Airflow con BashOperator.
"""
from __future__ import annotations
import pendulum
from airflow.models.dag import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.bash import BashOperator

default_args = {
    "owner": "catedra",
    "retries": 2,
    "retry_delay": pendulum.duration(minutes=1),
}

def extraer_incremental(**context):
    """Extrae de la API desde el watermark. TODO(grupo): completar con su API."""
    from scripts.ingesta import ingerir_incremental
    ingerir_incremental(data_interval_start=context["data_interval_start"])

with DAG(
    dag_id="pipeline_bcra",
    description="Pipeline integrador BCRA (extraer -> bronze -> dbt -> gold)",
    start_date=pendulum.datetime(2024, 1, 1, tz="America/Argentina/Cordoba"),
    schedule="@daily",
    catchup=False,
    default_args=default_args,
    tags=["proyecto-integrador", "bcra"],
) as dag:

    extraer = PythonOperator(
        task_id="extraer_a_bronze",
        python_callable=extraer_incremental,
    )

    dbt_build = BashOperator(
        task_id="dbt_silver_gold",
        bash_command="cd /opt/airflow/dbt && dbt build --profiles-dir .",
    )

    publicar_gold = BashOperator(
        task_id="publicar_gold_en_postgres",
        # Materializa la gold de DuckDB hacia PostgreSQL para serving/BI.
        bash_command="python /opt/airflow/scripts/publicar_gold.py",
    )

    extraer >> dbt_build >> publicar_gold
