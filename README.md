# Stack de Ingeniería de Datos — LCD · UCA Rosario · 2026

Entorno reproducible del proyecto integrador de la cátedra **Ingeniería de Datos**
(Licenciatura en Ciencias de Datos, 3.º año, 2.º semestre).

Todo el stack es open-source y se levanta con Docker Compose. Cada grupo lo ejecuta
en su propia máquina (modalidad *local-first*); para la defensa final, el pipeline
se despliega en el servidor de la cátedra.

---

## 1. Requisitos

- **Docker Desktop** (Windows/Mac) o **Docker Engine + plugin compose** (Linux).
- **8 GB de RAM** disponibles (el stack completo usa ~4-5 GB).
- ~5 GB de disco libre.
- `make` (opcional; en Windows se puede usar Git Bash o correr los comandos
  `docker compose` directamente).

## 2. Puesta en marcha

```bash
make up        # levanta minio, postgres, airflow y metabase
make ps        # verifica que los servicios estén "healthy"
```

Interfaces web (una vez levantado):

| Servicio | URL | Credenciales |
|---|---|---|
| MinIO (consola) | http://localhost:9001 | `minioadmin` / `minioadmin` |
| Airflow | http://localhost:8080 | `admin` / `admin` |
| Metabase | http://localhost:3000 | se configura en el primer uso |

Airflow tarda **1-2 minutos** en quedar disponible tras `make up`.

Para apagar:

```bash
make down      # detiene y conserva los datos
make clean     # detiene y BORRA los volúmenes (datos incluidos)
```

## 3. Componentes del stack

| Servicio | Rol en el ciclo de vida | Imagen |
|---|---|---|
| **minio** | Data Lake — object storage (protocolo S3) | `minio/minio` |
| **postgres** | Metadata de Airflow **+** warehouse de serving (gold) | `postgres:16` |
| **airflow** | Orquestación (DAGs, scheduling, reintentos, backfill) | build local |
| **metabase** | Business Intelligence sobre la capa gold | `metabase/metabase` |
| **dbt + DuckDB** | Transformación (silver/gold). *No es un servicio*: corre en Airflow o en el contenedor de trabajo | build local |

## 4. Estructura del repositorio

```
.
├── docker-compose.yml          # stack principal
├── docker-compose.work.yml     # contenedor de trabajo (notebooks / dbt interactivo)
├── Makefile                    # atajos operativos
├── docker/
│   ├── Dockerfile.airflow      # Airflow + dependencias del stack
│   ├── Dockerfile.work         # entorno de notebooks
│   ├── requirements.airflow.txt
│   └── requirements.work.txt
├── dags/
│   └── pipeline_bcra.py        # DAG de ejemplo (referencia semanas 10-11)
├── dbt/
│   ├── dbt_project.yml
│   ├── profiles.yml
│   ├── models/silver/          # tipado y limpieza
│   ├── models/gold/            # métricas para serving
│   └── seeds/                  # datos semilla (ver §6)
├── scripts/
│   ├── ingesta.py              # patrón de ingesta incremental idempotente
│   ├── publicar_gold.py        # materializa gold DuckDB -> PostgreSQL
│   └── init_gold_db.sql        # crea la base 'gold' al primer arranque
├── seed/                       # dataset semilla (copia de referencia)
└── notebooks/                  # se agregan los notebooks de las clases prácticas
```

## 5. Contenedor de trabajo (notebooks)

Los notebooks de las clases prácticas se ejecutan en un contenedor con todas las
librerías ya instaladas, sin instalar nada en la máquina del alumno:

```bash
# abre una shell en el contenedor de trabajo
make work

# dentro del contenedor, para levantar Jupyter:
jupyter lab --ip=0.0.0.0 --allow-root --no-browser
# luego abrir en el navegador la URL con token que imprime la consola
```

## 6. Dataset semilla (importante)

La carpeta `seed/` incluye un dataset **sintético con la forma de las series
monetarias del BCRA** (`idVariable`, `fecha`, `valor`) y su catálogo de variables.
Sirve para que los notebooks 3 a 6 y el proyecto dbt corran **sin depender de la
red**. Cuando cada grupo conecta la API real de su dominio, reemplaza esta semilla
por los datos extraídos.

> El dataset semilla **no** son datos oficiales del BCRA: son sintéticos, generados
> para desarrollo y para reproducir los patrones del curso.

## 7. Qué está validado y qué no

Este repositorio fue preparado con parte de su lógica ejecutada y verificada, y
parte pendiente de validación en un entorno con Docker. Se documenta con
transparencia:

**Validado ejecutando el código real (contra el dataset semilla):**
- Ingesta incremental con *watermark*, escritura Delta y reejecución idempotente.
- *Time-travel* sobre la tabla Delta (lectura de versiones anteriores).
- Proyecto dbt completo: seeds → modelos silver → modelo gold → tests de calidad
  (`dbt build` con todos los tests en verde).
- Consultas DuckDB sobre Parquet del lake.

**No validado en este entorno (requiere Docker; validar antes de usar en clase):**
- El arranque del stack completo con `docker compose up` (no había Docker en el
  entorno de preparación).
- La extracción HTTP real contra la API del BCRA (el entorno de preparación no
  tenía salida a esa API). El código de extracción sigue el patrón estándar, pero
  la celda/función que hace la llamada a la API está marcada como
  **"validar en tu entorno"**.
- La conexión de Metabase a la base `gold` y la publicación end-to-end vía DAG.

**Recomendación (metodología THINK → PLAN → VALIDATE → EXECUTE):** correr
`make up`, `make dbt-build` y una ejecución completa del notebook 02 contra la API
real **una vez**, en tu máquina, antes de entregar el material a los alumnos.

## 8. Notas de versiones

Las versiones de imágenes y librerías están fijadas en los `Dockerfile*` y
`requirements*.txt`. Si alguna imagen oficial cambia de forma incompatible, ajustar
la etiqueta correspondiente. Airflow usa los *constraints* oficiales de la versión
2.9.3 para resolver dependencias.
