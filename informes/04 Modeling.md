# Fase 4 — Modeling

**Proyecto:** BTS On-Time Performance, 2013–2023  
**Estado de la fase:** el ETL actual generó y concilió 67,837,504 filas en `dw_ready`. El experimento O4/O5 fue reejecutado sobre esa capa con particiones temporales. El cargador PostgreSQL y el pipeline Docker están implementados para el esquema actual; la evidencia guardada de base de datos corresponde a una carga piloto histórica y no demuestra aún una carga completa del nuevo `dw_ready`.
**Fuentes examinadas:** `4-Modeling/Diagrama Estrella - Vuelos`; `3-Data Preparation/02_etl.ipynb`; `3-Data Preparation/03_modelos_predictivos.ipynb`; `3-Data Preparation/04_Validacion_y_Carga_Piloto.ipynb`; `6-Deployment/load_data.py`; `6-Deployment/run_pipeline.py`; Business Understanding; enunciado.

## 1. Objetivo de modelado

El enunciado pide construir un modelo dimensional en estrella/constelación y, según los objetivos del grupo, evaluar clasificación predictiva con datos temporales. El esquema dimensional debe servir como estructura analítica para KPIs y dashboard; el modelo predictivo es una tarea separada y debe evaluarse con particiones que respeten el tiempo.

## 2. Modelo dimensional documentado

- **Hecho:** `fact_flights`.
- **Granularidad:** una fila representa una operación individual de vuelo BTS, incluidos cancelados y desviados.
- **Dimensiones:** `dim_fecha`, `dim_airline` y `dim_airport`; aeropuerto se usa en roles de origen y destino.
- **Atributos incluidos en el diseño de carga actual:** claves de fecha, aerolínea y aeropuertos, horarios programados locales y UTC, retrasos, indicadores de retraso, cancelación/desvío, distancia, duración programada, causas y archivo de origen. No se crean número de vuelo ni tiempos reales ausentes del Parquet.
- **Atributos de dimensiones:** el cargador genera fecha, código de aerolínea y atributos observados de aeropuerto, incluida zona horaria. Las coordenadas geográficas no están en el Parquet y no se incorporan.

```mermaid
erDiagram
    DIM_FECHA ||--o{ FACT_FLIGHTS : fecha
    DIM_AIRLINE ||--o{ FACT_FLIGHTS : aerolinea
    DIM_AIRPORT ||--o{ FACT_FLIGHTS : origen
    DIM_AIRPORT ||--o{ FACT_FLIGHTS : destino
    FACT_FLIGHTS {
        bigint flight_id
        int fecha_id
        int airline_id
        int origin_airport_id
        int destination_airport_id
        numeric departure_delay
        numeric arrival_delay
        numeric distance
        string flight_status
    }
```

Este diagrama resume el grano y las relaciones del modelo dimensional. El script `load_data.py` contiene el DDL que se alinea con el esquema actual de `dw_ready`; su ejecución integral con la versión recién generada aún debe documentarse.

## 3. Estado de la implementación dimensional

La validación guardada demuestra la creación de las tablas y la carga de dimensiones en el esquema piloto histórico; la ejecución más reciente del ETL confirma el conteo de la fuente que utilizará el cargador:

| Tabla del esquema piloto | Columnas | Filas verificadas en el piloto |
|---|---:|---:|
| `dim_fecha` | 12 | 4,017 |
| `dim_airline` | 3 | 21 |
| `dim_airport` | 10 | 396 |
| `fact_flights` | 38 | 509,519 en enero de 2013 |

En ese esquema piloto se registraron claves foráneas de fecha, aerolínea, aeropuerto de origen y destino. Las dimensiones tenían claves únicas y cero duplicados; la tabla de fechas cubría 2013-01-01 a 2023-12-31, con 21 aerolíneas y 396 aeropuertos. Estos conteos describen la validación del piloto, no una consulta al esquema cargado actualmente por `load_data.py`.

La evidencia de PostgreSQL corresponde a una **carga piloto de enero de 2013** y a una generación anterior del conjunto; no se localizó una carga histórica completa del `dw_ready` actual. El ETL recién ejecutado sí produce una capa completa y conciliada, y `load_data.py` junto con `run_pipeline.py` automatizan la preparación y carga. La ejecución extremo a extremo de esos scripts con la versión actual aún no está acreditada.

En la auditoría del piloto, 509,519 filas resolvieron fecha, aerolínea y aeropuertos, sin claves huérfanas. El lote quedó en 500,827 vuelos válidos, 7,561 cancelados y 1,131 desviados. Estos controles describen enero de 2013 y no sustituyen la validación integral del cargador sobre los 67.8 millones de registros actuales.

Las dimensiones de aeropuerto incluyen 396 identificadores observados y zona horaria, pero no latitud ni longitud. La dimensión aún no puede alimentar el mapa solicitado; se requiere incorporar y validar una fuente geográfica.

### Estado de validación y limitaciones

- **Completado:** Identificar tablas y columnas: esquema con `dim_fecha`, `dim_airline`, `dim_airport` y `fact_flights` (38 columnas).
- **Completado:** Confirmar roles de aeropuerto y claves foráneas de origen/destino.
- **Completado:** Verificar granularidad `Flights = 1` en `dw_ready` y el lote piloto.
- **Completado:** Medir correspondencia con dimensiones en el piloto: cero claves sin correspondencia.
- **Completado:** el ETL concilia `raw = clean + cuarentena` y `clean = dw_ready`; 67,837,504 filas quedaron en la capa analítica y 48 se enviaron a cuarentena.
- **Implementado:** `load_data.py` define el esquema dimensional y realiza carga por mes con auditoría de lotes; `run_pipeline.py` ejecuta los notebooks, genera un PDF de salidas y llama al cargador.
- **Pendiente de evidencia:** ejecutar y registrar el pipeline completo con el conteo actual de 67,837,504 filas. El valor predeterminado de `TOTAL_HISTORICO` en el cargador todavía indica 67,837,175, por lo que debe actualizarse o configurarse para que la validación de origen acepte la nueva versión.
- **Limitación:** no se dispone de coordenadas de aeropuerto para el mapa.

## 4. Modelos predictivos realizados

El notebook [D9] ejecuta dos tareas: O4 (retraso de llegada ≥15 minutos) y O5 (cancelación). Se compararon una baseline de clase mayoritaria, regresión logística, árbol de decisión y Random Forest. El periodo se dividió temporalmente en entrenamiento 2013–2021, validación 2022 y test 2023. Las transformaciones se ajustaron solo con train; los umbrales se seleccionaron maximizando F1 en validación y se congelaron antes de abrir test. Los scores no son probabilidades calibradas.

### O4 — Clasificación de retraso de llegada

En validación 2022, Random Forest fue seleccionado con umbral 0.4906, F1=0.3923 y AP=0.3220. En el test de 2023 (196,895 casos elegibles; 40,419 positivos), obtuvo F1=0.3875. El árbol alcanzó el mayor recall (0.6997) y AP (0.2945); Random Forest lideró F1, ROC-AUC y AP entre los candidatos. La baseline obtuvo accuracy de 0.7947 al predecir la clase mayoritaria, pero no detectó positivos.

| Modelo | Accuracy | Precision | Recall | F1 | ROC-AUC | AP |
|---|---:|---:|---:|---:|---:|---:|
| Baseline | 0.7947 | 0.0000 | 0.0000 | 0.0000 | 0.5000 | 0.2053 |
| Regresión logística | 0.5710 | 0.2717 | 0.6484 | 0.3829 | 0.6310 | 0.2880 |
| Árbol de decisión | 0.5314 | 0.2609 | 0.6997 | 0.3801 | 0.6307 | **0.2945** |
| Random Forest (seleccionado) | 0.5689 | 0.2735 | 0.6642 | **0.3875** | **0.6425** | 0.3063 |

Matriz de confusión del seleccionado: TN=85,170; FP=71,306; FN=13,573; TP=26,846. La sensibilidad es moderada, pero cerca de siete de cada diez alertas positivas son falsas (precisión 27.4%). Es un resultado exploratorio, no un sistema de alertas aprobado.

### O5 — Clasificación de cancelaciones

En validación 2022 se seleccionó regresión logística con umbral 0.6677, F1=0.0868 y AP=0.0430. El test contiene 200,000 vuelos y 2,610 cancelaciones (prevalencia 1.305%). La regresión logística alcanzó el F1, ROC-AUC y AP más altos; el árbol obtuvo mayor recall (0.5751), con precisión de 1.81%. La accuracy de baseline (0.9870) es engañosa porque no identifica ninguna cancelación.

| Modelo | Accuracy | Precision | Recall | F1 | ROC-AUC | AP |
|---|---:|---:|---:|---:|---:|---:|
| Baseline | **0.9870** | 0.0000 | 0.0000 | 0.0000 | 0.5000 | 0.0133 |
| Regresión logística (seleccionado) | 0.8947 | **0.0247** | 0.1835 | **0.0435** | **0.6259** | **0.0202** |
| Árbol de decisión | 0.5871 | 0.0181 | **0.5751** | 0.0351 | 0.5795 | 0.0160 |
| Random Forest | 0.7988 | 0.0194 | 0.2916 | 0.0364 | 0.6032 | 0.0183 |

Matriz de confusión del seleccionado: TN=178,464; FP=18,926; FN=2,131; TP=479. La precisión es 2.5% y el recall 18.4%; se generan cerca de 39 alertas falsas por cada cancelación detectada. El desempeño no justifica uso operativo.

Las curvas precisión–recall incluidas más abajo muestran que los modelos superan la prevalencia de referencia solo de forma limitada, sobre todo para cancelaciones.

## 5. Limitaciones metodológicas y trabajo futuro

- Ratificar la definición del Business Understanding: O4 retraso de llegada y O5 cancelación; resolver la contradicción del documento fuente.
- Mantener la etiqueta y el universo de O4/O5 documentados; confirmar su alineación con la versión final aprobada del Business Understanding.
- Excluir variables que solo se conocen después de la salida/resultado para evitar fuga de información.
- El preprocesamiento temporal y la estrategia de umbral ya se implementaron en el experimento; evaluar alternativas para el desbalance y conservar el registro de cada nueva versión.
- Acordar métricas y umbrales de aceptación según el costo relativo de falsos positivos/falsos negativos.
- Registrar versión del dataset, parámetros, semilla, código y resultados por periodo.

## 6. Evidencia que debe incorporarse para una futura validación

Anexar diagrama físico actualizado, DDL, scripts de carga, auditoría de integridad referencial y log de carga histórica completa. Para clasificación, conservar manifest, datos de muestra, umbrales y métricas de validación/test; acordar criterios de aceptación antes de considerar uso operativo.

## Nota de referencia

- **[D7]** `3-Data Preparation/02_etl.ipynb`, ejecución ETL con conteos conciliados.
- **[D9]** `3-Data Preparation/03_modelos_predictivos.ipynb`, RUN_ID `20261212T071301_582584Z`, resultados de validación 2022 y test 2023.

La validación del lote piloto está documentada en `3-Data Preparation/04_Validacion_y_Carga_Piloto.ipynb`. El ETL auditado y el experimento predictivo actual están en `02_etl.ipynb` [D7] y `03_modelos_predictivos.ipynb` [D9]. Los scripts de carga se encuentran en `6-Deployment/`; su ejecución completa con la versión vigente sigue pendiente de evidencia.


## Ejecución predictiva actual — 12 de diciembre de 2026

El experimento reproducible `03_modelos_predictivos.ipynb` (RUN_ID `20261212T071301_582584Z`) utiliza `dw_ready`, entrena con 2013–2021, valida con 2022 y prueba con 2023. Se seleccionaron Random Forest para O4 y regresión logística para O5 usando F1 de validación; los umbrales se mantuvieron congelados para test. Las muestras test incluyen 196,895 casos elegibles para retrasos y 200,000 para cancelaciones.

Los resultados actualizados del test son: O4, F1=0.3875, precision=0.2735, recall=0.6642 y AP=0.3063; O5, F1=0.0435, precision=0.0247, recall=0.1835 y AP=0.0202. O4 conserva utilidad exploratoria con una cantidad alta de falsas alertas. O5 no ofrece precisión suficiente para decisiones operativas.

## Visualización de los modelos en test 2023

![Curvas precisión–recall para retraso de llegada en la prueba 2023](figuras/modelo_test_2023_1.png)

*Figura: comparación de los cuatro candidatos para O4. La prevalencia de la clase positiva sirve como referencia; Random Forest logra AP aproximada de 0.30.*

![Curvas precisión–recall para cancelaciones en la prueba 2023](figuras/modelo_test_2023_2.png)

*Figura: comparación de los cuatro candidatos para O5. La precisión permanece baja y cercana a la prevalencia de cancelaciones; el resultado no respalda uso operativo.*

## Actualización final del modelo de cancelaciones — notebook [D10]

El notebook `2-Data Understanding/02_Analisis_Datos_Parquets.ipynb` incorpora una segunda ejecución exploratoria de O5, distinta del experimento comparativo [D9]. Utiliza un clasificador lineal `SGDClassifier`, muestreo de 25% por archivo, variables de calendario, ruta, aerolínea, distancia y tasas históricas calculadas con el segmento de entrenamiento. La separación configurada es entrenamiento hasta 2020, validación 2021 y prueba con registros posteriores a 2021 (2022–2023). El umbral que maximiza F1 en validación es 0.16. La notebook no conserva curvas ni una tabla de comparación de varios algoritmos para esta ejecución.

| Evaluación en el test ejecutado | ROC-AUC | PR-AUC | Precision cancelación | Recall cancelación | F1 |
|---|---:|---:|---:|---:|---:|
| Umbral 0.50 | 0.5839 | 0.0254 | 0.0273 | 0.4151 | 0.0512 |
| Umbral 0.16, elegido en validación | 0.5839 | 0.0254 | 0.0255 | 0.5753 | 0.0489 |

La salida ejecutada muestra 3,394,255 filas de test, de las cuales 67,278 son cancelaciones (prevalencia aproximada de 1.98%). Al umbral de validación, el reporte clasifica correctamente 57.53% de las cancelaciones, pero solo 2.55% de las alertas corresponde a una cancelación real. Este resultado no sustenta uso operativo. El texto markdown de la misma notebook menciona otro tamaño de test y otras métricas (ROC-AUC 0.5446, PR-AUC 0.0224 y umbral 0.360); esas cifras contradicen la salida guardada de la celda ejecutada. En este informe se prioriza la salida ejecutada y se deja registrada la discrepancia para corregir en la fuente. [D10]

Esta ejecución no invalida ni reemplaza matemáticamente el experimento de [D9]: ambos usan cortes temporales y diseños distintos. Para el informe actualizado, [D10] es la referencia más reciente de O5 y [D9] queda como comparación histórica independiente. O4 no se actualiza con un modelo en [D10], por lo que sus resultados anteriores se conservan como la única evidencia modelada de ese objetivo.

**[D10]** `2-Data Understanding/02_Analisis_Datos_Parquets.ipynb`, celdas ejecutadas de entrenamiento y evaluación de cancelaciones (PN8).
