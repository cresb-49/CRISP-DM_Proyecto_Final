# Fase 3 — Data Preparation

**Proyecto:** BTS On-Time Performance, 2013–2023  
**Estado (12-dic-2026):** existe un nuevo flujo propuesto en `02_etl.ipynb` y archivos locales de varias capas, pero la generación actual está incompleta y no supera la conciliación de conteos. La carga histórica en PostgreSQL documentada anteriormente corresponde a otra versión de `dw_ready`; no se ha demostrado que incluya la salida nueva.
**Fuentes examinadas:** `2-Data Understanding/01_Transformacion_CSV_Parquet.ipynb`; Parquet mensuales locales; `3-Data Preparation/02_etl.ipynb`; Parquet locales en `clean/`, `cuarentena/` y `dw_ready/`; `Untitled0.ipynb`; `6-Deployment/`.

## 1. Objetivo y flujo actual

La transformación nueva parte de 131 Parquet mensuales con **35 columnas** seleccionadas desde BTS, tipa los campos, valida reglas, separa filas a `clean` y `cuarentena` y deriva `dw_ready`. La tabla dimensional, los modelos y los indicadores solo deben consumir una versión completa y reconciliada.

```mermaid
flowchart LR
    A[CSV BTS] --> B[131 Parquet mensuales]
    B --> C[Tipado y validación ETL]
    C --> D[clean por año]
    C --> E[cuarentena con motivo]
    D --> F[dw_ready]
    F --> G[PostgreSQL y análisis]
```

El notebook `01_Transformacion_CSV_Parquet.ipynb` genera también Parquet consolidados anuales para exploración. Estos son una segunda representación de los datos mensuales y no se deben sumar juntos. La auditoría recursiva del mismo notebook los procesa a la vez y por eso infla el total a 135,675,104; el total mensual correcto es 67,837,552.

## 2. Reglas que define el nuevo ETL

| Regla | Tratamiento escrito en `02_etl.ipynb` |
|---|---|
| Fecha y calendario | Rechazar fecha inválida o discordante con año, mes, día y día de semana. |
| Campos básicos | Rechazar aerolínea, origen, destino u hora programada de salida nulos. |
| Ruta y distancia | Rechazar origen igual a destino y distancia nula/no positiva. |
| Estados | Rechazar indicadores inválidos y vuelos cancelados y desviados simultáneamente. |
| Cancelación | Validar que el código A/B/C/D exista solo para cancelados. |
| Duración y retrasos | Rechazar duración programada negativa, minutos de retraso de llegada negativos e indicadores `Del15` incoherentes. |
| Duplicados | Marcar copias exactas en las 35 columnas fuente; no usar `archivo_origen` para decidir igualdad. |
| Nulos estructurales | Conservar nulos cuando son aplicables por estado del vuelo; no imputar causas ni llegada por defecto. |
| Horas y derivaciones | Interpretar `2400` como medianoche, crear calendario/festivos, zonas horarias y horarios programados UTC. |

Las reglas están presentes en el código, pero `02_etl.ipynb` no contiene outputs guardados de una ejecución completa. Por ello se describen como reglas implementadas en el notebook, no como controles aprobados por una corrida exitosa.

## 3. Estado observado de los archivos

El 12 de diciembre se contaron las filas de los Parquet locales directamente. Los valores muestran que las capas no provienen de una única ejecución completa:

| Capa | Archivos por año | Filas observadas | Estado |
|---|---:|---:|---|
| `parquet_anio/` mensual | 131 | 67,837,552 | Inventario de fuente disponible; falta octubre de 2020. |
| `clean/` | 10 | 61,108,386 | Faltan las salidas de 2022. |
| `cuarentena/` | 10 | 41 | Faltan las salidas de 2022; cifra parcial, no total histórico. |
| `dw_ready/` | 11 | 67,837,518 | Incluye una partición 2022 aunque no existe en `clean`; mezcla de generaciones. |

La conciliación esperada es `raw = clean + cuarentena` y `clean = dw_ready`. Ninguna de las dos se puede acreditar con el estado local: faltan 6.7 millones de filas de 2022 en `clean` y `cuarentena`, mientras `dw_ready` aún conserva una partición de ese año. Además, la salida de `dw_ready` (67,837,518) no coincide con la ejecución anterior reportada (67,837,175). No se debe usar el conteo actual como cifra oficial ni presentar el 100% de carga histórica anterior como si cubriera esta versión.

## 4. Dependencias de versiones anteriores

Una generación previa de `dw_ready`, examinada en `Untitled0.ipynb`, reportó 67,837,175 registros, 58 columnas y carga de los 131 meses disponibles en PostgreSQL. Ese resultado es evidencia válida de aquella ejecución, pero la selección actual de 35 columnas excluye número de vuelo, horarios reales, duración real y tiempos de taxi. El esquema y los agregados no son intercambiables sin una comparación de columnas y conteos.

Las curvas de modelos y los indicadores EDA documentados en otras fases fueron calculados con versiones anteriores. La nueva transformación no ha sido usada para volver a entrenar o evaluar los modelos, recalcular KPIs ni actualizar la base de datos, según la evidencia disponible.

## 5. Criterios para cerrar la fase

- [ ] Ejecutar de principio a fin la transformación y el ETL sobre los 131 archivos mensuales.
- [ ] Eliminar o mover de forma controlada salidas antiguas para evitar que particiones obsoletas se mezclen con las nuevas.
- [ ] Verificar presencia de 11 años en `clean`, `cuarentena` y `dw_ready`; octubre 2020 debe seguir ausente por falta de fuente.
- [ ] Guardar outputs y log de ejecución, incluyendo conteos por año y mes y por motivo de cuarentena.
- [ ] Acreditar `raw = clean + cuarentena`, `clean = dw_ready` y cero registros de auditoría no justificados.
- [ ] Comparar el esquema actual con PostgreSQL, notebooks EDA y predicción; decidir la versión de datos oficial.
- [ ] Cargar la versión reconciliada a PostgreSQL y documentar el conteo actualizado.
- [ ] Recalcular métricas y figuras derivadas de los datos después de fijar la versión.

## Referencias de evidencia

- **[D6]** `2-Data Understanding/01_Transformacion_CSV_Parquet.ipynb`; selección de 35 variables, Parquet mensual/anual y control de inventario.
- **[D7]** `3-Data Preparation/02_etl.ipynb`; nuevo flujo y reglas declaradas. El notebook carece de salidas guardadas.
- **[D8]** Conteo local de Parquet de `parquet_anio/`, `clean/`, `cuarentena/` y `dw_ready/`, realizado el 12-dic-2026.
- **[D1]** `3-Data Preparation/Untitled0.ipynb`; generación anterior de `dw_ready` y carga a PostgreSQL, no equivalente al flujo nuevo.
