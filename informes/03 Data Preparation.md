# Fase 3 — Data Preparation

**Proyecto:** BTS On-Time Performance, 2013–2023  
**Estado de la fase:** el flujo ETL de `02_etl.ipynb` se ejecutó sobre los 131 archivos mensuales disponibles y regeneró `clean`, `cuarentena` y `dw_ready`. Los conteos concilian: 67,837,552 filas de origen = 67,837,504 limpias + 48 en cuarentena; `dw_ready` contiene las mismas 67,837,504 filas de `clean`. La ausencia de octubre de 2020 se debe a que ese archivo no está en la fuente.
**Fuentes examinadas:** `2-Data Understanding/01_Transformacion_CSV_Parquet.ipynb`; Parquet mensuales locales; `3-Data Preparation/02_etl.ipynb`; Parquet regenerados en `clean/`, `cuarentena/` y `dw_ready/`; `3-Data Preparation/04_Validacion_y_Carga_Piloto.ipynb`; `6-Deployment/`.

## 1. Objetivo y flujo actual

La transformación nueva parte de 131 Parquet mensuales con **35 columnas** seleccionadas desde BTS, tipa los campos, valida reglas, separa filas a `clean` y `cuarentena` y deriva `dw_ready`. La salida `dw_ready` constituye la versión analítica preparada para el modelado y la carga dimensional. El experimento predictivo se ejecutó posteriormente sobre esta capa.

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

La ejecución guardada completó los once años presentes en la fuente y generó las tres capas. La auditoría verificó la conciliación de conteos y reportó cero incidencias en las reglas estructurales enumeradas, con 21 duplicados exactos contabilizados en cuarentena.

## 3. Estado observado de los archivos

Los outputs de la ejecución del ETL registran el siguiente resultado para las capas regeneradas:

| Capa | Archivos por año | Filas observadas | Estado |
|---|---:|---:|---|
| `parquet_anio/` mensual | 131 | 67,837,552 | Inventario de fuente disponible; falta octubre de 2020. |
| `clean/` | 11 | 67,837,504 | Se regeneraron los años 2013–2023 con los meses disponibles. |
| `cuarentena/` | 11 | 48 | Incluye 21 duplicados exactos y otros registros rechazados por las reglas del ETL. |
| `dw_ready/` | 11 | 67,837,504 | Generado desde `clean`; conteo idéntico. |

La conciliación quedó verificada: `raw = clean + cuarentena` (67,837,552 = 67,837,504 + 48) y `clean = dw_ready`. La cuarentena representa aproximadamente 0.0001% del total de origen. Los 21 duplicados exactos están identificados; la selección de 35 campos no permite asegurar deduplicación operativa cuando dos registros de un mismo vuelo difieren en algún atributo.

## 4. Dependencias de versiones anteriores

Una generación previa de `dw_ready`, examinada en `04_Validacion_y_Carga_Piloto.ipynb`, reportó 67,837,175 registros, 58 columnas y carga de los 131 meses disponibles en PostgreSQL. Ese resultado es evidencia válida de aquella ejecución, pero la selección actual de 35 columnas excluye número de vuelo, horarios reales, duración real y tiempos de taxi. El esquema y los agregados no son intercambiables sin una comparación de columnas y conteos.

El experimento de clasificación de `03_modelos_predictivos.ipynb` utiliza la salida `dw_ready` generada por este ETL. La carga piloto y la automatización de carga histórica están documentadas en los materiales de validación y despliegue; la ejecución completa de una carga PostgreSQL con la versión actual debe distinguirse de la validación local del ETL.

## 5. Resultado y recomendaciones

- El conjunto procesado contiene 67,837,504 registros válidos y 48 registros en cuarentena, a partir de 67,837,552 filas raw.
- Las capas `clean` y `dw_ready` concilian y contienen once particiones anuales, con octubre de 2020 ausente porque no existe en la fuente.
- La cuarentena es acotada, aunque sus 48 registros deben conservarse con sus motivos para auditoría.
- Para una deduplicación por vuelo más sólida se requiere recuperar un identificador operativo, como número de vuelo, que no forma parte de las 35 columnas seleccionadas.
- Las métricas de análisis y los modelos predictivos deben vincularse a la versión de datos y al identificador de ejecución correspondiente.

## Referencias de evidencia

- **[D6]** `2-Data Understanding/01_Transformacion_CSV_Parquet.ipynb`; selección de 35 variables, Parquet mensual/anual y control de inventario.
- **[D7]** `3-Data Preparation/02_etl.ipynb`; ejecución auditada con conteos conciliados y capas regeneradas.
- **[D8]** Auditoría local de `parquet_anio/`, `clean/`, `cuarentena/` y `dw_ready/`, realizada el 12-dic-2026; verifica 67,837,552 filas raw, 67,837,504 limpias, 48 en cuarentena y 67,837,504 en `dw_ready`.
- **[D1]** `3-Data Preparation/04_Validacion_y_Carga_Piloto.ipynb`; generación anterior de `dw_ready` y carga a PostgreSQL, no equivalente al flujo nuevo.

## Actualización final para trazabilidad analítica — 12 de diciembre de 2026

El notebook final de análisis [D10] recorre los Parquet disponibles y ofrece resultados de perfilado y métricas para el informe. Estos análisis no regeneran ni alteran las capas ETL: la referencia de preparación sigue siendo la ejecución auditada de `02_etl.ipynb` [D7]. Por tanto, los resultados agregados de [D10] se identifican como exploratorios sobre los archivos fuente, y no como una conciliación independiente de `clean` y `dw_ready`.

La exploración encontró 21 duplicados exactos adicionales en los archivos mensuales y señala que no se deben mezclar los Parquet mensuales con los consolidados anuales al contar vuelos. El proceso ETL ya puso en cuarentena 21 duplicados exactos dentro de sus 48 registros rechazados. No se asume que ambas detecciones sean idénticas registro a registro sin una conciliación de llaves y archivos. La capa analítica final mantiene 67,837,504 filas. [D7, D10]

**[D10]** `2-Data Understanding/02_Analisis_Datos_Parquets.ipynb`, fuente del último perfilado exploratorio y de los indicadores incorporados al informe final.
