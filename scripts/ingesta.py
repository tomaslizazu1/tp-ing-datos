"""
Ingesta incremental idempotente hacia la capa bronze (Delta Lake sobre MinIO).

Este módulo concentra el patrón de ingesta validado en el notebook 02:
  - lectura del watermark (máxima fecha ya cargada en bronze)
  - extracción SOLO de lo nuevo (carga incremental)
  - escritura en Delta con append
  - reejecución idempotente (deduplicación en la capa silver de dbt)

TODO(grupo): la función `extraer_de_api` es la única parte específica del
dominio. Reemplazar por la llamada real a la API elegida.
"""
from __future__ import annotations
import os
import pandas as pd
from deltalake import DeltaTable, write_deltalake

LAKE = os.environ.get("BRONZE_PATH", "s3://lake/bronze/series")
STORAGE_OPTIONS = {
    "AWS_ACCESS_KEY_ID": os.environ.get("AWS_ACCESS_KEY_ID", "minioadmin"),
    "AWS_SECRET_ACCESS_KEY": os.environ.get("AWS_SECRET_ACCESS_KEY", "minioadmin"),
    "AWS_ENDPOINT_URL": os.environ.get("AWS_ENDPOINT_URL", "http://minio:9000"),
    "AWS_ALLOW_HTTP": "true",
    "AWS_S3_ALLOW_UNSAFE_RENAME": "true",
}

def leer_watermark() -> str | None:
    """Máxima fecha ya presente en bronze, o None si la tabla no existe."""
    try:
        df = DeltaTable(LAKE, storage_options=STORAGE_OPTIONS).to_pandas()
        return None if df.empty else df["fecha"].max()
    except Exception:
        return None

def extraer_de_api(desde: str | None) -> pd.DataFrame:
    """TODO(grupo): implementar la extracción real desde la API elegida.

    Debe devolver un DataFrame con, al menos, una columna 'fecha' (YYYY-MM-DD)
    y traer solo registros con fecha > `desde` cuando `desde` no sea None.
    """
    raise NotImplementedError("Completar con la API del grupo (ver notebook 02).")

def ingerir_incremental(data_interval_start=None) -> int:
    wm = leer_watermark()
    nuevos = extraer_de_api(desde=wm)
    if nuevos.empty:
        return 0
    write_deltalake(LAKE, nuevos, mode="append", storage_options=STORAGE_OPTIONS)
    return len(nuevos)
