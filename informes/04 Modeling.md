# Fase 4 — Modeling

**Proyecto:** BTS On-Time Performance, 2013–2023  
**Estado (revisión 12-dic-2026):** la ejecución histórica de PostgreSQL y los modelos O4/O5 corresponden a versiones anteriores del conjunto. El nuevo ETL local está incompleto y no se ha demostrado que su esquema alimente el modelo estrella o que los clasificadores se hayan reevaluado con él.
**Fuentes examinadas:** `4-Modeling/Diagrama Estrella - Vuelos`; `2-Data Understanding/tabla_vuelos_bts.sql`; `3-Data Preparation/Untitled0.ipynb` (outputs de celdas 76–95); Business Understanding; enunciado.

## 1. Objetivo de modelado

El enunciado pide construir un modelo dimensional en estrella/constelación y, según los objetivos del grupo, evaluar clasificación predictiva con datos temporales. El esquema dimensional debe servir como estructura analítica para KPIs y dashboard; el modelo predictivo es una tarea separada y debe evaluarse con particiones que respeten el tiempo.

## 2. Modelo dimensional documentado

- **Hecho:** `fact_flights`.
- **Granularidad:** una fila representa una operación individual de vuelo BTS, incluidos cancelados y desviados.
- **Dimensiones:** `dim_fecha`, `dim_airline` y `dim_airport`; aeropuerto se usa en roles de origen y destino.
- **Medidas/atributos propuestos:** identificador de vuelo, aerolínea, aeropuertos, fecha, retrasos de salida/llegada, distancia y estado. Se indica verificar `Flights = 1`, deduplicación e integridad referencial.
- **Datos de Lookup pendientes en el diagrama:** nombre de aerolínea; nombre, latitud y longitud del aeropuerto; zona horaria por aeropuerto pendiente de validación; festivo en dimensión fecha.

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

Este diagrama Mermaid resume el grano y las relaciones indicadas por el artefacto del proyecto; los nombres/tipos exactos deben confirmarse con el DDL físico y la carga final. No reemplaza la imagen/diagrama original.

## 3. Estado de la implementación dimensional

El notebook actualizado demuestra creación de las cuatro tablas en PostgreSQL y carga de las dimensiones:

| Tabla | Columnas | Filas verificadas |
|---|---:|---:|
| `dim_fecha` | 12 | 4,017 |
| `dim_airline` | 3 | 21 |
| `dim_airport` | 10 | 396 |
| `fact_flights` | 38 | 509,519 en el piloto de enero de 2013 |

Se registran las claves foráneas de fecha, aerolínea, aeropuerto de origen y aeropuerto de destino. Las dimensiones tienen claves únicas y cero duplicados. La tabla de fechas cubre 2013-01-01 a 2023-12-31; las dimensiones de aerolínea y aeropuerto contienen 21 aerolíneas y 396 aeropuertos, con carga correcta registrada.

Una consulta previa encontró `fact_flights = 0`; después se ejecutó y auditó una **carga piloto de 2013-01**. Una ejecución posterior del pipeline reportó 67,837,175 filas y los 131 meses disponibles en PostgreSQL [D4], usando una generación anterior de `dw_ready`. Los Parquet locales actuales corresponden a otro flujo: `clean` carece de 2022 y `dw_ready` mezcla esa partición con una nueva generación. No hay evidencia de que esta nueva versión se haya cargado a PostgreSQL ni de conciliación con `fact_flights`.

En la auditoría piloto, las 509,519 filas resolvieron fecha, aerolínea y aeropuertos; hubo cero duplicados de negocio, cero claves sin correspondencia, cero identificadores faltantes, cero granularidades inválidas y cero inconsistencias en los controles de retraso/distancia/duración aplicados. El lote quedó en 500,827 válidos, 7,561 cancelados y 1,131 desviados.

Las dimensiones tienen correspondencia completa con el Lookup, pero los **396 aeropuertos presentan coordenadas nulas**. La dimensión no puede alimentar aún el mapa exigido; hace falta integrar una fuente geográfica.

### Validaciones que exige cerrar

- [x] Identificar tablas y columnas: esquema con `dim_fecha`, `dim_airline`, `dim_airport` y `fact_flights` (38 columnas).
- [x] Confirmar roles de aeropuerto y claves foráneas de origen/destino.
- [x] Verificar granularidad `Flights = 1` en `dw_ready` y el lote piloto.
- [x] Medir correspondencia con dimensiones en el piloto: cero claves sin correspondencia.
- [ ] Conciliar filas raw, `clean`, `cuarentena`, `dw_ready` y la carga histórica anterior de PostgreSQL.
- [ ] Confirmar que el esquema final de 35 columnas puede alimentar el DDL y dimensiones vigentes; documentar los campos que ya no están disponibles.
- [ ] Repetir la carga histórica después de regenerar y aprobar todas las particiones.
- [ ] Completar coordenadas: 396/396 están nulas; timezone y festivos sí figuran en las dimensiones inspeccionadas.
- [ ] Adjuntar DDL y scripts reproducibles con evidencia del entorno PostgreSQL/Docker.

## 4. Modelos predictivos realizados

El notebook [D2] ejecuta dos tareas: O4 (retraso de llegada ≥15 minutos) y O5 (cancelación). Se compararon una baseline de clase mayoritaria, regresión logística, árbol de decisión y Random Forest. El periodo se dividió temporalmente en entrenamiento 2013–2021, validación 2022 y test 2023. Las transformaciones se ajustaron solo con train; los umbrales se seleccionaron maximizando F1 en validación y se congelaron antes de abrir test. Los scores no son probabilidades calibradas.

### O4 — Clasificación de retraso de llegada

En validación, Random Forest fue seleccionado con umbral 0.4928, F1=0.3909 y AP=0.3152. En el test de 2023 (196,847 casos elegibles; 41,745 positivos), obtuvo F1=0.3912. El árbol dio el mayor recall (0.6818) y AP (0.2982 fue ligeramente superior a RF, aunque RF lideró F1 y ROC-AUC). La baseline obtuvo accuracy alta (0.7879) al predecir la clase mayoritaria, pero no detectó positivos.

| Modelo | Accuracy | Precision | Recall | F1 | ROC-AUC | AP |
|---|---:|---:|---:|---:|---:|---:|
| Baseline | 0.7879 | 0.0000 | 0.0000 | 0.0000 | 0.5000 | 0.2121 |
| Regresión logística | 0.5701 | 0.2785 | 0.6460 | 0.3892 | 0.6257 | 0.2915 |
| Árbol de decisión | 0.5373 | 0.2679 | 0.6818 | 0.3846 | 0.6262 | **0.2982** |
| Random Forest (seleccionado) | 0.5662 | 0.2785 | 0.6573 | **0.3912** | **0.6361** | 0.2979 |

Matriz de confusión del seleccionado: TN=84,026; FP=71,076; FN=14,308; TP=27,437. La sensibilidad es moderada, pero siete de cada diez alertas positivas son falsas aproximadamente (precisión 27.9%). Es un resultado exploratorio, no un sistema de alertas aprobado.

### O5 — Clasificación de cancelaciones

En validación se seleccionó regresión logística con umbral 0.7222, F1=0.0876 y AP=0.0430. El test contiene 200,000 vuelos y 2,658 cancelaciones (prevalencia 1.329%). La regresión logística alcanzó el F1 y ROC-AUC más altos, mientras que el árbol consiguió mayor recall (0.4722), con precisión de apenas 1.66%. La accuracy de baseline (0.9867) es engañosa porque no identifica ninguna cancelación.

| Modelo | Accuracy | Precision | Recall | F1 | ROC-AUC | AP |
|---|---:|---:|---:|---:|---:|---:|
| Baseline | **0.9867** | 0.0000 | 0.0000 | 0.0000 | 0.5000 | 0.0133 |
| Regresión logística (seleccionado) | 0.9230 | **0.0260** | 0.1313 | **0.0434** | **0.6181** | **0.0202** |
| Árbol de decisión | 0.6206 | 0.0166 | **0.4722** | 0.0320 | 0.5743 | 0.0171 |
| Random Forest | 0.8679 | 0.0226 | 0.2118 | 0.0409 | 0.6017 | 0.0192 |

Matriz de confusión del seleccionado: TN=184,253; FP=13,089; FN=2,309; TP=349. La precisión es 2.6% y el recall 13.1%; aproximadamente 38 alertas falsas por cada cancelación detectada. El desempeño no justifica uso operativo.

Las curvas precisión–recall incluidas más abajo muestran que los modelos superan la prevalencia de referencia solo de forma limitada, sobre todo para cancelaciones.

## 5. Decisiones metodológicas que faltan

- Ratificar la definición del Business Understanding: O4 retraso de llegada y O5 cancelación; resolver la contradicción del documento fuente.
- Mantener la etiqueta y el universo de O4/O5 documentados; confirmar su alineación con la versión final aprobada del Business Understanding.
- Excluir variables que solo se conocen después de la salida/resultado para evitar fuga de información.
- El preprocesamiento temporal y la estrategia de umbral ya se implementaron en el experimento; evaluar alternativas para el desbalance y conservar el registro de cada nueva versión.
- Acordar métricas y umbrales de aceptación según el costo relativo de falsos positivos/falsos negativos.
- Registrar versión del dataset, parámetros, semilla, código y resultados por periodo.

## 6. Evidencia requerida

Anexar diagrama físico actualizado, DDL, scripts de carga, auditoría de integridad referencial y log de carga histórica completa. Para clasificación, conservar manifest, datos de muestra, umbrales y métricas de validación/test; acordar criterios de aceptación antes de considerar uso operativo.

## Nota de referencia

La creación de tablas, relaciones, dimensiones y piloto se verificaron en outputs guardados de `3-Data Preparation/Untitled0.ipynb` [D1]. Las celdas 99–102 documentan una carga histórica posterior de la versión anterior [D4]. La revisión del 12-dic-2026 observó que el ETL nuevo tiene salidas locales incompletas/no conciliadas [D7, D8]; no se debe atribuir la carga anterior a estas salidas.


## Revisión general — 11 de diciembre de 2026

Se incorporó un experimento reproducible para O4 y O5 en `10_modelos_predictivos_BTS_prediccion.ipynb` [D2]. Se compararon baseline, regresión logística, árbol de decisión y Random Forest. Preprocesamiento (imputación, escalado y codificación) se ajustó solo con train; el umbral se eligió maximizando F1 en validación 2022. Las variables de fecha exacta y número de vuelo no se usan como predictores; horarios programados se codifican cíclicamente. El score no está calibrado como probabilidad.

| Objetivo | Modelo elegido en validación | Umbral | F1 validación | AP validación |
|---|---|---:|---:|---:|
| O4 Retraso ≥15 min | Random Forest | 0.4928 | 0.3909 | 0.3152 |
| O5 Cancelación | Regresión logística | 0.7222 | 0.0876 | 0.0430 |

La muestra test corresponde a 2023. Se reporta en [D2], con umbrales congelados y sin selección posterior al test. El modelo dimensional también progresó: la evidencia de carga ahora cubre los 131 meses presentes en el inventario [D4], reemplazando el estado anterior de piloto mensual. Esto no resuelve la ausencia fuente de octubre de 2020 ni la falta de coordenadas en el lookup aeroportuario.


## Visualización de los modelos en test 2023

![Curvas precisión–recall para retraso de llegada en la prueba 2023](figuras/modelo_test_2023_1.png)

*Figura: comparación de los cuatro candidatos para O4. La prevalencia de la clase positiva sirve como referencia; Random Forest logra AP aproximada de 0.30.*

![Curvas precisión–recall para cancelaciones en la prueba 2023](figuras/modelo_test_2023_2.png)

*Figura: comparación de los cuatro candidatos para O5. La precisión permanece baja y cercana a la prevalencia de cancelaciones; el resultado no respalda uso operativo.*
