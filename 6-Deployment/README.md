# Pipeline BTS y carga con PostgreSQL/Citus

## Ejecutar el flujo completo

Desde la raíz del repositorio, crea la configuración local una sola vez y define una contraseña para PostgreSQL:

```sh
cp 6-Deployment/.env.example 6-Deployment/.env
# Edita DB_PASSWORD en 6-Deployment/.env
docker compose --env-file 6-Deployment/.env -f 6-Deployment/docker-compose.yml up --build
```

Compose inicia Citus y, cuando su healthcheck está listo, ejecuta automáticamente:

1. `2-Data Understanding/01_Transformacion_CSV_Parquet.ipynb`
2. `3-Data Preparation/01_Exploracion_Calidad.ipynb`
3. `3-Data Preparation/02_etl.ipynb`
4. Genera `6-Deployment/results/resultados_pipeline.pdf` con las salidas de los notebooks.
5. Ejecuta `6-Deployment/load_data.py`, que crea el esquema estrella, deriva y carga dimensiones a partir de los Parquet y carga los vuelos por mes.

Los notebooks ejecutados también quedan guardados en `6-Deployment/results/`. El contenedor comparte el directorio del proyecto, por lo que Parquet, PDF y notebooks ejecutados quedan disponibles en el host. La imagen instala las dependencias desde el `requirements.txt` general de la raíz.

## Esquema y dimensiones

El SQL de inicio habilita Citus. `load_data.py` crea los esquemas `dw` y `audit`, las dimensiones y la tabla de hechos; luego llena las dimensiones con los valores observados en `dw_ready` antes de insertar vuelos. Así no hace falta cargar catálogos manualmente por separado.

El modelo refleja los campos que realmente produce `3-Data Preparation/02_etl.ipynb`. No fabrica número de vuelo, tiempos de operación real, rodajes ni descripciones de catálogos que no existan en esos Parquet. Los campos de dimensiones sin dato disponible se omiten o quedan representados solo por la información observada.

`MAX_MESES` limita los meses a cargar y `TOTAL_MESES` valida la cantidad de meses de origen. No se valida el total de filas, ya que puede variar entre conjuntos de datos. El puerto local predeterminado de Citus es `15433`. Para el conjunto de datos actual, que no contiene octubre de 2020, ajusta `TOTAL_MESES` si difiere del valor predeterminado.

Para iniciar solo la base sin disparar el pipeline, ejecuta `docker compose ... up -d citus`. Los datos persisten en `citus_data`; `docker compose down -v` elimina permanentemente el volumen y la base.
