# Carga de vuelos con PostgreSQL/Citus

## Iniciar Citus

Desde la raíz del repositorio:

```sh
cp 6-Deployment/.env.example 6-Deployment/.env
# Edita DB_PASSWORD en 6-Deployment/.env
docker compose --env-file 6-Deployment/.env -f 6-Deployment/docker-compose.yml up -d
```

El puerto local predeterminado es `15433`. La extensión `citus` se habilita al crear el volumen por primera vez. Los datos persisten en el volumen `citus_data`.

## Preparar el modelo

El script de carga **no crea el esquema ni las dimensiones**. Antes de ejecutarlo, crea `dw` y `audit`, las tablas del modelo dimensional y de auditoría, y carga las dimensiones y `audit.archivos_origen` según las celdas anteriores de `3-Data Preparation/Untitled0.ipynb`.

Los archivos Parquet deben estar en `3-Data Preparation/dw_ready` (o en el directorio indicado por `DW_READY`). Instala dependencias e inicia el ETL desde la raíz:

```sh
python3 -m venv .venv
. .venv/bin/activate
pip install -r 6-Deployment/requirements.txt
set -a
. 6-Deployment/.env
set +a
python 6-Deployment/load_flights.py
```

Configura `MAX_MESES` para limitar los meses por ejecución. `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER` y `DB_PASSWORD` controlan la conexión; los totales esperados de referencia se pueden ajustar con `TOTAL_MESES` y `TOTAL_HISTORICO`.

> El volumen conserva los datos incluso al bajar el servicio. `docker compose down -v` elimina permanentemente el volumen y la base de datos.
