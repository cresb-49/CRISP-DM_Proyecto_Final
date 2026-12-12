# Proyecto Integrador de Análisis de Datos

## Análisis de puntualidad y operaciones aéreas en Estados Unidos, 2013–2023

**Curso:** Introducción al Análisis de Datos  
**Institución:** Ingeniería para la Industria con Especialidad en Ciencias de la Computación  
**Integrantes:** Carlos Benjamin Pac Flores; Fernando Rubén Ocaña Ixcot; Pedro Ricardo Gordillo González; Carlos Alexis Ovalle De León; Randy Marcelino Sum Coyoy; Mario Alejandro Cano Almengor  
**Docente:** No indicado en los archivos revisados  
**Fecha:** Guatemala, diciembre de 2026

> **Actualización final al 12 de diciembre de 2026.** El ETL auditado conserva 67,837,504 filas en `clean` y `dw_ready`, y 48 en cuarentena. El notebook final `02_Analisis_Datos_Parquets.ipynb` se incorporó como [D10] para actualizar la exploración descriptiva y la evidencia de O5. Sus resultados de cancelación se reportan separadamente del experimento anterior [D9] porque usan otro diseño. El pipeline Docker y los scripts de carga están preparados; no se encontró evidencia de carga histórica integral con la versión actual, dashboard publicado ni pruebas con usuarios.

## Documentos auditables que sustentan este informe

Cada fase cuenta con un documento que resume alcance, métodos, evidencia, resultados y limitaciones:

| Fase | Documento fuente |
|---|---|
| Business Understanding | [01 Business Understanding.md](01%20Business%20Understanding.md) |
| Data Understanding | [02 Data Understanding.md](02%20Data%20Understanding.md) |
| Data Preparation | [03 Data Preparation.md](03%20Data%20Preparation.md) |
| Modeling | [04 Modeling.md](04%20Modeling.md) |
| Evaluation | [05 Evaluation.md](05%20Evaluation.md) |
| Deployment | [06 Deployment.md](06%20Deployment.md) |

## Resumen ejecutivo

Este proyecto desarrolla una solución analítica para estudiar la puntualidad de los vuelos comerciales de Estados Unidos reportados por el Bureau of Transportation Statistics (BTS). El trabajo cubre el periodo 2013–2023 y parte de la necesidad de integrar archivos mensuales independientes. La transformación selecciona 35 de las 110 columnas fuente y conserva un esquema analítico derivado con atributos temporales y de aeropuerto. La capa actual `dw_ready` está conciliada; el experimento predictivo fue actualizado sobre esta salida, mientras que algunos indicadores descriptivos y la carga piloto corresponden a análisis previos.

La fuente local contiene 131 Parquet mensuales y 67,837,552 filas; falta octubre de 2020. Una auditoría que suma los archivos mensuales y anuales duplica el inventario. La ejecución ETL produjo 67,837,504 filas en `clean`, 48 en cuarentena y 67,837,504 en `dw_ready`. El análisis final [D10] aporta indicadores descriptivos sobre los Parquet y una nueva evaluación de cancelación; se advierte que no todos sus conteos están conciliados con el ETL ni entre las propias celdas del notebook.

La comparación por aerolínea y los patrones temporales sugieren diferencias entre segmentos, aunque deben validarse con filtros, tamaños de muestra y ponderación definidos. La carga integral del nuevo conjunto en PostgreSQL no está acreditada: el cargador automatizado conserva un conteo esperado anterior que debe actualizarse. El ranking aeroportuario sigue descartado por tasas incompatibles con los agregados generales. No se localizaron pruebas de usuarios ni dashboard publicado.

## 1. Introducción

La puntualidad del transporte aéreo influye en la coordinación de las operaciones, la planificación de recursos y la experiencia de los pasajeros. Los registros de BTS ofrecen información histórica sobre horarios programados y reales, aerolíneas, aeropuertos, retrasos, cancelaciones, desvíos y causas de demora. Su volumen y estructura requieren procesos de integración y reglas consistentes antes de comparar segmentos.

El proyecto analiza la tabla histórica Reporting Carrier On-Time Performance para los años 2013 a 2023. El problema de negocio planteado consiste en que los archivos mensuales aislados no proporcionan por sí solos una vista histórica consolidada ni indicadores comparables para priorizar aeropuertos, periodos o aerolíneas. La solución integra preparación reproducible, un modelo dimensional y análisis visual; además, evalúa clasificadores para estimar retrasos y cancelaciones con información disponible antes de la salida programada.

### 1.1 Objetivo general

Desarrollar una solución analítica integral y reproducible, basada en los registros de vuelos reportados por BTS entre 2013 y 2023, para identificar patrones temporales y geográficos de puntualidad, evaluar el desempeño de las aerolíneas y apoyar la priorización operativa mediante un modelo dimensional, indicadores estandarizados y un dashboard interactivo.

### 1.2 Objetivos específicos

1. **O1 — Priorización aeroportuaria:** identificar aeropuertos con mayor incidencia y severidad de retrasos de llegada, considerando tasa, volumen y duración.
2. **O2 — Patrones temporales:** analizar la recurrencia de retrasos por año, mes, día de la semana y hora programada.
3. **O3 — Comparación de aerolíneas:** comparar la puntualidad de aerolíneas que operaron las mismas rutas en los mismos años.
4. **O4 — Clasificación preventiva del riesgo:** evaluar si se puede clasificar un retraso de llegada de al menos 15 minutos usando información disponible antes de la salida programada.
5. **O5 — Riesgo de cancelación:** evaluar si los datos disponibles antes de la salida programada permiten clasificar la cancelación de un vuelo y superar una regla de referencia.

> La formulación de O4 no es consistente en todos los apartados del Business Understanding: el alcance analítico lo define como clasificación de retrasos, mientras que un requerimiento vincula O4 con clima/geografía. Se conserva aquí la definición explícita de clasificación preventiva y se deja el análisis de causas como análisis descriptivo complementario. La definición deberá ratificarse en la versión institucional del alcance para asegurar consistencia entre objetivos y resultados.

## 2. Fase 1 — Business Understanding

El detalle de objetivos, Canvas, KPIs, roles, metas y contradicciones pendientes se mantiene en [01 Business Understanding.md](01%20Business%20Understanding.md).

### 2.1 Problema y decisión de negocio

Los archivos mensuales del BTS deben integrarse y normalizarse para obtener una vista histórica comparable. La decisión que la solución pretende apoyar es priorizar aeropuertos, aerolíneas y periodos que requieran auditoría o intervención en materia de puntualidad, considerando frecuencia, duración, volumen de operaciones y causas reportadas.

Los usuarios previstos son responsables de planificación de operaciones de aerolíneas y gestores de infraestructura aeroportuaria. Para la validación académica, los integrantes del grupo pueden actuar como usuarios de prueba. No se dispone de evidencia de que una aerolínea o aeropuerto haya patrocinado o adoptado el producto.

Los roles documentados asignan a Carlos Pac Flores como Data Administrator; Fernando Ocaña como BI Analyst; Randy Sum y Carlos Alexis Ovalle como Data Analysts; y Mario Cano y Pedro Gordillo como Data Engineering. Las responsabilidades incluyen gobernanza y documentación, modelo dimensional y validación de KPIs, análisis exploratorio e interpretación, y construcción de ETL/base de datos, respectivamente.

### 2.2 Data Product Canvas

| Categoría | Definición para el proyecto |
|---|---|
| **Problema** | La información mensual fragmentada dificulta comparar históricamente el desempeño de puntualidad. |
| **Solución** | Integrar y preparar datos, modelarlos en un esquema dimensional y presentar indicadores en un dashboard; evaluar clasificación predictiva si se completa la fase de modelado. |
| **Datos** | Reporting Carrier On-Time Performance de BTS, 2013–2023; la transformación actual selecciona 35 columnas de 110. Falta octubre de 2020. Coordenadas y clima externo no se consideran integrados. |
| **Hipótesis** | Existen diferencias temporales y entre aeropuertos/aerolíneas en la tasa y severidad de retrasos; la viabilidad de anticipar cancelaciones se evaluará con particiones temporales y comparación contra baseline. |
| **Actores** | Usuarios potenciales de operaciones aéreas; estudiantes/docente como usuarios de validación académica. |
| **Acciones** | Consultar rankings y tendencias; investigar los segmentos priorizados; validar cualquier recomendación con el equipo de operaciones antes de aplicarla. |
| **KPIs** | Tasa de retraso de llegada (K1), puntualidad (K2), duración media de retrasos (K3), cancelación (K4), desvío (K5), participación de causas (K6) y cobertura válida (K7). K8 se marcó como eliminado por falta de datos. |
| **Baseline y valor** | La referencia es la tasa global y los promedios por ruta comparables. La línea base por aeropuerto debe recalcularse; el notebook actual contiene tasas de 93–96% incompatibles con el promedio anual. No se cuantifica ahorro económico por falta de costos. |
| **Riesgos** | Falta de un mes de 2020, calidad de campos con nulos estructurales, datos históricos no equivalentes entre periodos, comparaciones con muestras pequeñas y ausencia de clima externo comprobada. |
| **Rendimiento e impacto** | Se espera facilitar la identificación de hasta diez aeropuertos prioritarios y sustentar al menos tres recomendaciones; la utilidad debe validarse con usuarios. No se afirma impacto operativo observado. |

### 2.3 Criterios de aceptación del proyecto

El Business Understanding establece: al menos tres recomendaciones fundamentadas; coincidencia exacta entre KPIs de SQL y dashboard; mínimo de 100 vuelos válidos por grupo para rankings oficiales; seis vistas del dashboard; pruebas de usabilidad sin bloqueos críticos; reproducibilidad del ETL y SQL; y evaluación formal de modelos. La evidencia disponible no permite confirmar aún el cumplimiento integral de estos criterios.

Los indicadores de puntualidad se definen con las fórmulas siguientes:

| KPI | Definición |
|---|---|
| K1 — Tasa de retraso de llegada | Vuelos retrasados (M03) / vuelos válidos (M02) × 100. |
| K2 — Tasa de puntualidad | Vuelos puntuales (M04) / vuelos válidos (M02) × 100. |
| K3 — Duración media de retrasos | Minutos de retraso de vuelos retrasados (M08) / vuelos retrasados (M03). |
| K4 — Tasa de cancelación | Vuelos cancelados (M05) / vuelos elegibles para estado (M07) × 100. |
| K5 — Tasa de desvío | Vuelos desviados (M06) / vuelos elegibles para estado (M07) × 100. |
| K6 — Participación por causa | Minutos de una causa / minutos atribuidos a todas las causas (M17) × 100. |
| K7 — Volumen y cobertura válida | M02 y M02 / total de vuelos (M01) × 100. |
| K8 — Diferencia programado vs. real | Retirado en el documento por falta de datos/definición aprobada. |

## 3. Fase 2 — Data Understanding

La ficha de fuente, inventario mensual, diccionario, reglas de calidad y cifras anuales está en [02 Data Understanding.md](02%20Data%20Understanding.md).

### 3.1 Fuente, alcance y unidad de análisis

La fuente principal es BTS TranStats, tabla Reporting Carrier On-Time Performance. El periodo objetivo es del 1 de enero de 2013 al 31 de diciembre de 2023. El enunciado asigna ese intervalo al Grupo 5. El grano analítico es una operación de vuelo reportada; las métricas de llegada se atribuyen al aeropuerto de destino y las métricas de salida al aeropuerto de origen.

La carpeta `parquet_anio/` contiene 131 archivos mensuales y 67,837,552 filas raw. La transformación actual selecciona 35 campos, mientras que un `dw_ready` de una ejecución anterior tenía 58. El notebook nuevo de transformación también crea Parquet anuales consolidados; recorrer de forma recursiva los mensuales y anuales genera un falso total de 135,675,104. Las cifras del dataset deben asociarse siempre con su versión y con el tipo de partición utilizado. **[D6]**

La ejecución actual del ETL generó once particiones anuales en `clean`, `cuarentena` y `dw_ready`. Los conteos concilian: 67,837,552 filas de origen = 67,837,504 limpias + 48 en cuarentena; `clean` y `dw_ready` contienen el mismo total. La generación histórica de 67,837,175 filas se conserva como antecedente y no describe la capa actual. **[D7, D8]**

### 3.2 Variables y definiciones operativas

El diccionario del proyecto documenta variables de periodo, aerolínea, origen/destino, desempeño de salida/llegada, cancelaciones/desvíos, resumen de vuelo, causas de retraso y retornos a puerta. Los identificadores y códigos se tratan como categorías; los retrasos se expresan en minutos y la distancia en millas. Las horas de origen vienen como `HHMM`; BTS utiliza `2400` para representar medianoche.

Para los indicadores de puntualidad, el proyecto define:

- **Vuelos válidos (V):** `Cancelled = 0`, `Diverted = 0` y retraso de llegada informado.
- **Vuelo retrasado (R):** vuelo válido con retraso de llegada de al menos 15 minutos.
- **Vuelo puntual (P):** vuelo válido con retraso inferior a 15 minutos.
- **Vuelos elegibles para estado (E):** registros con indicadores válidos de cancelación y desvío.

Los vuelos cancelados y desviados se mantienen como estados independientes; no se incorporan a la tasa de retraso de llegada cuando no existe llegada al destino programado.

### 3.3 Calidad y hallazgos exploratorios

Los indicadores y figuras EDA de esta subsección proceden de análisis exploratorios previos sobre la fuente mensual. No se han recalculado sobre la capa `clean` y deben interpretarse como resultados descriptivos preliminares; la auditoría de calidad sobre los 131 archivos mensuales y las métricas predictivas posteriores sí cuentan con ejecuciones actualizadas.

La exploración de calidad encontró que muchos nulos son estructurales: los campos de llegada no aplican a vuelos cancelados o desviados, el código de cancelación solo aplica a vuelos cancelados y las causas de demora no se informan para vuelos sin retraso de al menos 15 minutos. Por ello, un nulo no se sustituye automáticamente por cero.

La distribución de faltantes está dominada por campos que dependen del estado del vuelo o por causas no aplicables a todos los casos. Esta gráfica sirve como panorama general; los 972 registros con retrasos incompletos fuera de los casos explicados se analizan por separado y no deben confundirse con todos los nulos estructurales.

![Cantidad de valores nulos por variable](figuras/faltantes_por_variable.png)

*Figura 1. Conteo de valores nulos de las variables examinadas en el EDA. Los faltantes en código de cancelación y causas son en gran parte estructurales; no representan por sí solos errores de calidad.*


El notebook de calidad reporta cinco vuelos normales con datos de llegada incompletos y 350 vuelos de 9E en mayo de 2018 con campos de llegada inconsistentes. También identifica cuatro vuelos con retraso igual o superior a 15 minutos sin causas completas, trece filas con cancelación y desvío simultáneos y cuatro registros repetidos según la clave compuesta de vuelo utilizada. Los valores extremos se conservan cuando son plausibles; se proponen validaciones para valores imposibles y revisión de tiempos de rodaje extremos.

Las fechas `Year`, `Month` y `DayOfWeek` se reportan consistentes con `FlightDate`. Las horas imposibles no convertibles fueron cero en la revisión. `2400` se interpreta como `00:00`; el ajuste de fecha al cruzar zonas horarias requiere tratarse por separado.

La transformación actual no incorpora coordenadas aeroportuarias; por ello, el mapa geográfico continúa pendiente. El cargador actual deriva las dimensiones de aeropuerto desde los campos disponibles en `dw_ready`, incluida la zona horaria, pero no agrega latitud ni longitud. **[D7]**

El diagnóstico UTC identifica aproximadamente 22.3 millones de desfases sospechosos entre horas locales y UTC; 22,172,646 resultan compatibles con sumar 24 horas y 127,228 quedan para revisión. Dos celdas del notebook difieren por seis casos en el total sospechoso. Estos conteos requieren revisar la conversión de medianoche antes de interpretarlos como errores de retraso. **[D1]**

La distribución de `ArrDelay` se concentra cerca de cero y presenta una cola hacia retrasos prolongados. En el desglose por intervalos, 62.48% de los vuelos válidos llegó antes de lo programado, 18.70% registró entre 0 y 14 minutos y 12.78% tuvo retrasos de 15–59 minutos; los retrasos de 60 minutos o más suman aproximadamente 6.04%. [D3]

![Histograma de retrasos de llegada](figuras/distribucion_retraso_llegada.png)

*Figura 2. Distribución de `ArrDelay` en la muestra analizada. La cola derecha muestra que una fracción menor de vuelos concentra demoras largas.*

![Diagrama de caja de retrasos de llegada](figuras/dispersion_retrasos_boxplot.png)

*Figura 3. Diagrama de caja de `ArrDelay` sin mostrar valores extremos, para facilitar la lectura de la dispersión central. Complementa el histograma; no sustituye la revisión de demoras extremas.*

![Vuelos por intervalo de retraso](figuras/vuelos_por_intervalo_retraso.png)

*Figura 4. Porcentaje de vuelos válidos por intervalo de `ArrDelay`, calculado tras eliminar duplicados exactos en los archivos procesados. El umbral de 15 minutos separa la categoría objetivo de retraso.*


### 3.4 Línea base temporal

La agregación anual del notebook de análisis reporta los indicadores siguientes:

| Año | Tasa de retraso K1 (%) | Puntualidad K2 (%) | Duración media K3 (min) | Cancelación K4 (%) | Cobertura válida K7 (%) |
|---:|---:|---:|---:|---:|---:|
| 2013 | 20.28 | 79.72 | 56.68 | 1.51 | 98.27 |
| 2014 | 21.85 | 78.15 | 56.68 | 2.18 | 97.57 |
| 2015 | 18.61 | 81.39 | 58.91 | 1.54 | 98.19 |
| 2016 | 17.41 | 82.59 | 62.07 | 1.17 | 98.58 |
| 2017 | 18.45 | 81.55 | 63.93 | 1.46 | 98.32 |
| 2018 | 19.12 | 80.88 | 64.71 | 1.62 | 98.13 |
| 2019 | 19.11 | 80.89 | 69.02 | 1.82 | 97.93 |
| 2020 | 9.94 | 90.06 | 62.45 | 6.44 | 93.40 |
| 2021 | 17.19 | 82.81 | 65.93 | 1.72 | 98.05 |
| 2022 | 21.08 | 78.92 | 67.28 | 2.69 | 97.07 |
| 2023 | 20.56 | 79.44 | 69.01 | 1.28 | 98.47 |

La tasa K1 más alta de la tabla es 21.85% en 2014 y la más baja es 9.94% en 2020. La tasa de 2020 debe interpretarse con cautela por la ausencia de octubre y el cambio excepcional en el volumen de operaciones. La duración media reportada entre vuelos retrasados pasó de 56.68 minutos en 2013 a 69.01 minutos en 2023.

Estas cifras proceden de un notebook que elimina duplicados exactos por archivo. Antes de adoptarlas como baseline oficial se deben conciliar con las reglas de deduplicación del ETL y con el dataset limpio.

Como vista adicional de severidad, el EDA muestra la media y mediana anual de `ArrDelay` para todos los vuelos válidos. La media es positiva en la mayoría de años y la mediana es negativa, consistente con una distribución asimétrica: la mayoría puede llegar antes o cerca del horario, mientras una cola de demoras eleva el promedio. En 2020 ambas medidas caen, pero ese año carece de octubre y tuvo un volumen operativo excepcional; no debe interpretarse como mejora estructural sin análisis adicional. Esta gráfica no es la tasa K1 ni la media restringida a vuelos retrasados (K3).

![Evolución anual de media, mediana y rango intercuartílico de ArrDelay](figuras/evolucion_anual_retraso_media_mediana.png)

*Figura 5. Media, mediana y rango intercuartílico anual de retraso de llegada en vuelos válidos. La media y K3 usan universos distintos.*


## 4. Fase 3 — Data Preparation

El proceso de transformaciones, criterios de cuarentena, conteos y checks se documenta en [03 Data Preparation.md](03%20Data%20Preparation.md).

### 4.1 Proceso de preparación

El flujo nuevo toma 131 Parquet mensuales producidos a partir de CSV, con 35 columnas. Convierte fechas, horas e indicadores a tipos apropiados, conserva la ruta del archivo, aplica validaciones y separa filas limpias de las que tienen motivo de cuarentena. El código también deriva calendario, feriados, zonas horarias y horarios programados UTC. Los valores vacíos pasan a nulos; las causas estructuralmente ausentes no se imputan. La ejecución guardada del ETL generó las capas finales y registró los conteos de auditoría. **[D6, D7]**

La ejecución del ETL registró 67,837,504 filas en `clean`, 48 en cuarentena y 67,837,504 en `dw_ready`, con once particiones anuales. Se verificaron `raw = clean + cuarentena` y `clean = dw_ready`. Octubre de 2020 continúa ausente en la fuente; no se encontró evidencia de que esta versión se haya cargado integralmente en PostgreSQL. **[D7]**

### 4.2 Resultado de preparación y validación de versiones

La siguiente conciliación resume la ejecución vigente del ETL:

| Artefacto | Filas reportadas | Observación |
|---|---:|---|
| Fuente raw mensual | 67,837,552 | 131 archivos mensuales; falta octubre de 2020. |
| `clean` | 67,837,504 | Once particiones anuales. |
| `cuarentena` | 48 | 21 duplicados exactos y 27 registros por otras reglas. |
| `dw_ready` | 67,837,504 | Coincide con `clean`. |

El ETL actual conserva outputs de ejecución y supera las conciliaciones establecidas: `raw = clean + cuarentena` y `clean = dw_ready`. Por tanto, la cifra vigente de la capa analítica es 67,837,504 filas. La carga histórica de 67,837,175 filas y 58 columnas se mantiene como antecedente de otra generación y no describe la versión actual. **[D1, D7]**

### 4.3 Flujo ETL

```mermaid
flowchart LR
    A[CSV BTS] --> B[131 Parquet mensuales]
    B --> C[ETL y reglas de calidad]
    C --> D[clean por año]
    C --> E[cuarentena con motivo]
    D --> F[dw_ready]
    F --> G[PostgreSQL y análisis]
```

## 5. Fase 4 — Modeling

El esquema, las validaciones dimensionales, los resultados predictivos previos y sus límites están desglosados en [04 Modeling.md](04%20Modeling.md).

### 5.1 Modelo dimensional

El esquema dimensional documentado contiene hechos de vuelos y dimensiones de fecha, aerolínea y aeropuerto, con aeropuerto en los roles de origen y destino. La validación del esquema piloto verificó las dimensiones (4,017 fechas, 21 aerolíneas y 396 aeropuertos) y las claves foráneas; no representa una carga integral del esquema actual. El script actual `load_data.py` define un esquema adaptado a las columnas presentes en `dw_ready`; la carga integral de esa versión aún no está demostrada. **[D1]**

La validación de PostgreSQL documenta un lote piloto de enero de 2013. Los scripts Docker actuales automatizan la ejecución del ETL y la carga por lotes, pero el cargador conserva un conteo predeterminado anterior (67,837,175) que debe ajustarse a las 67,837,504 filas actuales antes de ejecutar la carga completa. Las coordenadas aeroportuarias no se incluyen en los datos y siguen pendientes para el mapa.

```mermaid
erDiagram
    DIM_FECHA ||--o{ FACT_FLIGHTS : fecha
    DIM_AIRLINE ||--o{ FACT_FLIGHTS : aerolinea
    DIM_AIRPORT ||--o{ FACT_FLIGHTS : origen
    DIM_AIRPORT ||--o{ FACT_FLIGHTS : destino
    FACT_FLIGHTS {
        bigint flight_id
        int airline_id
        int origin_airport_id
        int destination_airport_id
        int fecha_id
        numeric departure_delay
        numeric arrival_delay
        numeric distance
        string flight_status
    }
```

> El diagrama anterior resume el diseño conceptual documentado. Los nombres y tipos deben cotejarse con el SQL físico final antes de presentar el modelo como implementado.

### 5.2 Modelado predictivo

Se ejecutaron O4 (clasificación de retraso de llegada ≥15 minutos) y O5 (clasificación de cancelaciones) con baseline, regresión logística, árbol de decisión y Random Forest. Se usó partición temporal: train 2013–2021, validación 2022 y test 2023. El umbral se eligió con F1 en validación y quedó congelado para test. Las métricas detalladas y gráficos están en [04 Modeling.md](04%20Modeling.md) y [05 Evaluation.md](05%20Evaluation.md).

Para O4 se seleccionó Random Forest (F1=0.3875; recall=0.6642; precision=0.2735). En 196,895 casos de test, clasificó correctamente 26,846 retrasos y generó 71,306 falsas alarmas; dejó 13,573 retrasos sin detectar. El árbol obtuvo mayor recall (0.6997), mientras que regresión logística alcanzó F1=0.3829. La baseline tuvo accuracy 0.7947, pero recall y F1 iguales a cero, por lo que accuracy no es una medida suficiente.

Para O5 se seleccionó regresión logística (F1=0.0435; recall=0.1835; precision=0.0247). De 200,000 casos de test, detectó 479 de 2,610 cancelaciones y produjo 18,926 falsas alarmas; dejó 2,131 cancelaciones sin detectar. El árbol alcanzó mayor recall (0.5751), pero con precision de 0.0181 y 81,478 falsas alarmas. La baseline obtuvo accuracy 0.9870 al predecir no cancelación para todos los casos, sin detectar una sola cancelación.

En consecuencia, el modelo de retrasos tiene capacidad discriminativa modesta y requiere definir el costo aceptable de alertas falsas. El modelo de cancelaciones no es apto para activar decisiones operativas en su estado actual. Los scores no son probabilidades calibradas, el test es una muestra y no se evaluó el efecto de una intervención real. [D9]

![Curvas precisión–recall para retraso de llegada en la prueba 2023](figuras/modelo_test_2023_1.png)

*Figura 6. Curvas precisión–recall de los candidatos para O4. El árbol tiene AP ligeramente mayor, mientras Random Forest fue elegido por F1 en validación y obtuvo el mejor F1/ROC-AUC en test.*

![Curvas precisión–recall para cancelaciones en la prueba 2023](figuras/modelo_test_2023_2.png)

*Figura 7. Curvas precisión–recall para O5. Los candidatos quedan próximos a la prevalencia de 1.305%, evidencia visual de una capacidad de ranking limitada.*


## 6. Fase 5 — Evaluation

La evaluación detallada de resultados exploratorios, criterios, límites y validaciones pendientes se encuentra en [05 Evaluation.md](05%20Evaluation.md).

### 6.1 Resultados exploratorios disponibles

**Patrones temporales.** La agregación 2013–2023 reporta las tasas más altas en junio (23.49%), julio (22.67%) y diciembre (21.09%); septiembre presenta 14.82%, noviembre 15.05% y octubre 15.85%. Por día de semana, viernes (20.53%) y jueves (20.36%) superan a sábado (16.95%) y martes (17.31%). Por hora programada, el notebook identifica valores cercanos a 26% entre las 18:00 y las 20:00 y 7.94% a las 05:00. Estos son agregados del periodo; todavía no prueban que el patrón se repita de forma consistente en cada año.

![Retraso promedio de llegada por mes](figuras/retraso_promedio_por_mes.png)

*Figura 8. Media de minutos de `ArrDelay` por mes, distinta de la tasa de retraso ≥15 minutos. Junio y julio presentan mayor severidad media; noviembre y septiembre, menor.*


![Tasa de retraso por mes](figuras/tasa_retrasos_por_mes.png)

*Figura 9. Tasas agregadas por mes calendario. Junio y julio muestran los valores más altos; la falta de octubre de 2020 afecta la cobertura, aunque la agregación incluye otros años para ese mes.*

![Tasa de retraso por día de la semana](figuras/tasa_retrasos_por_dia_semana.png)

*Figura 10. Tasa de retraso por día de semana. Viernes y jueves presentan mayores tasas agregadas que sábado y martes; no implica causalidad.*

![Tasa de retraso por hora programada](figuras/tasa_retrasos_por_hora_programada.png)

*Figura 11. Tasa según hora programada de salida. Se observa un aumento durante la tarde y primeras horas de la noche; debe revisarse por año y aeropuerto antes de proponer cambios operativos.*


**Comparación entre aerolíneas.** La comparación de grupos compartidos por ruta y año identifica a DL con una diferencia media de −3.30 puntos porcentuales respecto del promedio de retrasos de sus competidoras en 6,215 grupos; YX presenta −2.53 y VX −2.44. B6 (+4.32), F9 (+3.81) y G4 (+3.51) tienen las mayores diferencias positivas en esa tabla.

| Aerolínea | Grupos ruta-año comparados | Diferencia media (puntos porcentuales) |
|---|---:|---:|
| DL | 6,215 | −3.30 |
| YX | 2,863 | −2.53 |
| VX | 385 | −2.44 |
| B6 | 2,493 | +4.32 |
| F9 | 2,993 | +3.81 |
| G4 | 285 | +3.51 |

El resultado es exploratorio: debe aplicarse el mínimo de 100 vuelos válidos por grupo requerido por el proyecto y explicitar la ponderación antes de formular rankings definitivos.

![Retraso promedio de llegada por aerolínea](figuras/retraso_promedio_por_aerolinea.png)

*Figura 12. Retraso medio en minutos por aerolínea sin ajustar por rutas ni periodos. Es una vista descriptiva agregada y no debe interpretarse como comparación justa de desempeño entre compañías.*


![Diferencia de retraso por aerolínea frente a sus pares en grupos ruta-año](figuras/diferencia_retraso_aerolineas_ruta_anio.png)

*Figura 13. Diferencia media de tasa de retraso respecto al promedio del grupo ruta-año compartido. Valores negativos indican menor tasa que el promedio de pares. Es un resultado exploratorio: faltan verificar el mínimo de vuelos por grupo y el método de ponderación antes de usarlo como ranking oficial.*


**Aeropuertos.** El notebook muestra tasas de retraso de aproximadamente 93–96% en los primeros aeropuertos del ranking, cifras que no son compatibles con las tasas generales anuales de 9.94–21.85%. Por esta inconsistencia no se publican como resultado. Se debe recalcular O1 con el conjunto limpio, verificar que el numerador y denominador compartan universo, confirmar el conteo de vuelos por aeropuerto durante todo el periodo y repetir la conciliación con SQL. No se inserta esa gráfica de ranking porque los valores aún no son confiables.

**Validación piloto.** Para enero de 2013, la carga piloto reporta 509,519 vuelos: 500,827 válidos, 7,561 cancelados y 1,131 desviados. De los válidos, 88,210 tuvieron retraso de llegada ≥15 minutos, equivalente a 17.61%. En ese lote, la auditoría registra cero duplicados de negocio, claves de dimensión no resueltas, IDs faltantes, granularidad inválida, flags de retraso incoherentes, distancias inválidas o duraciones negativas. La carga tardó 44.89 segundos (aprox. 11,350 filas por segundo). El notebook estima 23.87 GiB para almacenar todo el periodo mediante extrapolación lineal desde el piloto; el tamaño de la base histórica no se midió. Esta cifra de demora es mensual y no sustituye la tasa anual o global. Se reportan 56 horarios programados UTC incompletos y 1,190 vuelos operados sin horario real UTC. **[D1]**

**Causas y modelos.** Aunque el dataset incluye `WeatherDelay` y otras causas, no se localizó integración de meteorología externa ni un informe completo de distribución de causas. La clasificación de retrasos y cancelaciones sí fue evaluada temporalmente; los resultados, gráficos y matrices están documentados en las secciones de modelado y evaluación de este informe.

### 6.2 Evaluación frente a los criterios

| Criterio | Resultado de revisión |
|---|---|
| Al menos cuatro objetivos | El documento plantea cinco, pero la formulación de O4 y el conteo de objetivos requieren alineación. |
| Línea base de negocio | Hay tasas anuales exploratorias; falta reconciliarlas con ETL/dataset clean. |
| Mínimo 100 vuelos por grupo | Definido en Business Understanding; pendiente aplicar y documentar en los resultados O1/O3. |
| Tres modelos y baseline | Cuatro candidatos (incluida baseline) evaluados para O4 y O5 en test temporal 2023; métricas documentadas, umbrales de aceptación aún no acordados. |
| Matriz de confusión e indicadores | Métricas y matrices reportadas para los modelos seleccionados; curvas precisión–recall incluidas. |
| Coherencia SQL vs. dashboard | No localizada evidencia de conciliación. |
| Validación con usuarios | El criterio está definido; actas/resultados no localizados. |
| Tres recomendaciones fundamentadas | Se proponen a continuación como líneas de acción sujetas a validar O1 y resultados finales. |

### 6.3 Limitaciones

El periodo carece de octubre de 2020. Los vuelos y aerolíneas atraviesan cambios de operación y cobertura en el tiempo, lo que limita la comparación directa. Los nulos de causas son en buena parte estructurales y no equivalen a cero. Los campos de `WeatherDelay` reportan una atribución de minutos, no observaciones meteorológicas independientes. Los resultados de aeropuerto y algunos conteos deben reconciliarse; las cifras exploratorias no deben usarse como base de asignación de recursos hasta resolver esas discrepancias. No se dispone de costos operativos para estimar ahorro monetario ni de evidencia de despliegue en producción.

## 7. Fase 6 — Deployment

Los requisitos de dashboard, operación, monitoreo y evidencia de despliegue están en [06 Deployment.md](06%20Deployment.md).

La solución de despliegue contempla publicar un dashboard en Looker Studio conectado al modelo dimensional, con seis vistas: puntualidad por aerolínea, mapa geográfico por aeropuerto, distribución de retrasos, comparación programado vs. real, rankings y filtros por fecha, aerolínea y aeropuerto. El enunciado también solicita repositorio GitHub, manual técnico, uso de contenedores y una presentación de 10–15 minutos.

El repositorio contiene un pipeline Docker para ejecutar notebooks, generar un PDF de resultados y cargar el modelo dimensional. Aun así, no se encontró evidencia de ejecución completa de la carga actual, enlace al dashboard, pruebas de usuario ni manual operativo completo. El mapa sigue pendiente porque no se han incorporado coordenadas verificadas. El script de carga debe actualizar su conteo esperado antes de procesar el `dw_ready` vigente.

## 8. Conclusiones y recomendaciones

La revisión confirma que BTS ofrece una base amplia para estudiar puntualidad y que el equipo completó una preparación reproducible con controles de calidad y conteos conciliados. También se ejecutó una evaluación temporal de clasificadores sobre la salida actual. Los indicadores anuales, diferencias temporales y comparaciones entre aerolíneas se mantienen como análisis exploratorios previos y requieren validar filtros, denominadores y cobertura antes de presentarse como conclusiones definitivas.

La evidencia no permite todavía afirmar que el ranking aeroportuario sea válido ni que los modelos hayan superado criterios operativos, pues estos no fijan umbrales de desempeño. El dashboard y la validación con usuarios tampoco están demostrados. O4 cuenta con resultados exploratorios; O5 presenta precisión insuficiente para operación.

1. **Cerrar el despliegue reproducible:** alinear el conteo de validación del cargador con 67,837,504 filas, ejecutar el pipeline y conservar logs de carga y auditoría.
2. **Validar los resultados descriptivos:** recalcular el ranking aeroportuario, verificar el mínimo de 100 vuelos por grupo y conciliar las métricas con SQL.
3. **Definir uso de los modelos:** acordar umbrales y costos de errores; mejorar el clasificador de cancelaciones antes de considerar alertas.
4. **Completar la entrega analítica:** publicar el dashboard, incorporar coordenadas verificadas y documentar pruebas con usuarios, operación y mantenimiento.

Estas recomendaciones son acciones para completar y validar el proyecto; no representan beneficios operativos ya observados.

## Referencias

**Nota de referencia [D1].** La evidencia de la validación dimensional y carga piloto procede de `3-Data Preparation/04_Validacion_y_Carga_Piloto.ipynb`; la carga piloto corresponde a enero de 2013 y no representa el periodo completo.

Bureau of Transportation Statistics. (2024). *TranStats Data Library*. U.S. Department of Transportation. https://www.transtats.bts.gov/

**[D1] Equipo del proyecto.** (2026, 12 de diciembre). *04_Validacion_y_Carga_Piloto.ipynb* [Cuaderno Jupyter de validación dimensional y carga piloto]. Proyecto Integrador de Análisis de Datos.

**[D3] Equipo del proyecto.** (2026). *Analisis_Datos_Parquets.ipynb* y *proyectoAnalisis.ipynb* [Cuadernos Jupyter de análisis exploratorio]. Proyecto Integrador de Análisis de Datos.

**[D6] Equipo del proyecto.** (2026, 12 de diciembre). *01_Transformacion_CSV_Parquet.ipynb* [Cuaderno Jupyter de transformación e inventario de datos]. Proyecto Integrador de Análisis de Datos.

**[D7] Equipo del proyecto.** (2026, 12 de diciembre). *02_etl.ipynb* [Cuaderno Jupyter de preparación y auditoría ETL]. Proyecto Integrador de Análisis de Datos.

**[D8] Equipo del proyecto.** (2026, 12 de diciembre). Auditoría de las capas Parquet locales [Revisión de conteos y conciliación]. Proyecto Integrador de Análisis de Datos.

**[D9] Equipo del proyecto.** (2026, 12 de diciembre). *03_modelos_predictivos.ipynb* [Cuaderno Jupyter de evaluación predictiva, RUN_ID `20261212T071301_582584Z`]. Proyecto Integrador de Análisis de Datos.

Han, J., Kamber, M., & Pei, J. (2022). *Data mining: Concepts and techniques* (4th ed.). Morgan Kaufmann.

Kimball, R., & Ross, M. (2013). *The data warehouse toolkit: The definitive guide to dimensional modeling* (3rd ed.). Wiley.

Larose, D. T., & Larose, C. D. (2019). *Discovering knowledge in data: An introduction to data mining* (3rd ed.). Wiley.

Sharma, S. (2021). *Data engineering with Python*. Packt Publishing.

## Anexos recomendados para complementar la entrega

- Diccionario de datos actualizado con las variables realmente empleadas.
- Inventario mensual y resumen de calidad con conteos conciliados.
- Canvas Data Product consolidado a diez categorías.
- Diagrama estrella físico y scripts de creación/carga.
- Tablas completas de métricas, rankings y comparación de modelos.
- Matrices de confusión y conciliación SQL vs. dashboard.
- Capturas legibles del dashboard y evidencia de pruebas con usuarios.
- Manual de instalación y presentación final.

## Actualización final por módulos con base en [D10] — 12 de diciembre de 2026

Esta actualización incorpora los resultados ejecutados en `2-Data Understanding/02_Analisis_Datos_Parquets.ipynb`. Cuando esta notebook contradice sus propios textos o los conteos auditados del ETL, el informe presenta la salida ejecutada como evidencia del análisis, conserva la discrepancia explícita y no la eleva a hallazgo confirmado.

### Resultados globales de puntualidad y operación

Entre los vuelos válidos con `ArrDelay` disponible, el retraso medio de llegada fue 4.70 minutos, la mediana −6 minutos, el percentil 90 36 minutos y el percentil 99 180 minutos. El 62.48% llegó antes de la hora programada y el 18.83% tuvo retraso de al menos 15 minutos. La puntualidad global calculada sobre vuelos operados fue 81.17%; al considerar cancelaciones y desvíos como incumplimientos dentro de la base total, fue 79.35%, con una brecha de 1.82 puntos porcentuales. [D10]

La tasa de retraso ≥15 minutos fue más alta en junio (23.49%), julio (22.67%) y diciembre (21.09%); por día de semana, viernes (20.53%) y jueves (20.36%); por hora programada, entre 18:00 y 20:00 los valores rondan 26%. Son comparaciones agregadas del periodo 2013–2023, no demuestran que el patrón se repita cada año ni que el calendario cause el retraso. [D10]

En 2020, que solo contiene once meses, la puntualidad fue 90.06% entre vuelos válidos y 84.12% con penalización de cancelaciones/desvíos; la brecha subió a 5.94 puntos y la tasa de cancelación fue 6.44%. Este año no debe compararse sin mencionar la cobertura incompleta y el cambio excepcional en las operaciones. [D10]

La correlación de Pearson entre `DepDelay` y `ArrDelay` fue 0.9571; entre `Distance` y `CRSElapsedTime`, 0.9833. Las correlaciones de retrasos con distancia y duración programada estuvieron cerca de cero en una muestra de 1.31 millones. El análisis de causas muestra a `LateAircraftDelay` como principal participación en la mayoría de años (39–42%); `CarrierDelay` fue la causa con mayor participación entre 2020 y 2023. Las causas BTS son atribuciones registradas, no observaciones independientes que prueben causalidad. [D10]

### Actualización de resultados por objetivo y fase

| Módulo/objetivo | Resultado actualizado | Estado para el informe |
|---|---|---|
| Business Understanding | Se mantienen los cinco objetivos O1–O5 y los KPI definidos. La nueva evidencia de O5 es exploratoria; no se han acordado umbrales de aceptación operativa. | Alcance documentado; falta ratificar contradicciones del documento fuente. |
| Data Understanding | La notebook informa 131 Parquet mensuales, 67,837,552 filas y ausencia de octubre de 2020. Reporta 21 duplicados exactos adicionales en 13 archivos, pero estos conteos se mantienen separados de los 21 duplicados identificados por el ETL hasta conciliar registros. | Actualizado con salvedad de posible mezcla de Parquet mensuales/anuales en recorridos recursivos. |
| Data Preparation | La salida ETL auditada se mantiene en 67,837,504 filas limpias, 48 en cuarentena y 67,837,504 en `dw_ready`. El notebook D10 aporta análisis sobre Parquet fuente; no reemplaza las capas preparadas. | Conciliación ETL completada; carga histórica en PostgreSQL no demostrada. |
| Modeling — O4 | D10 no ejecuta un nuevo modelo de retrasos. Se conserva como antecedente la evaluación temporal de D9 (test 2023). | Resultado exploratorio previo; no confundir con PN8. |
| Modeling/Evaluation — O5 | En la salida ejecutada de D10, prueba 2022–2023, con umbral 0.16: n=3,394,255; 67,278 cancelaciones; ROC-AUC 0.5839, PR-AUC 0.0254, precision 0.0255, recall 0.5753 y F1 0.0489. El umbral 0.50 dio precision 0.0273, recall 0.4151 y F1 0.0512. | No apto para uso operativo por baja precision; la narración de D10 reporta otras cifras y debe corregirse. |
| Deployment | No se halló dashboard publicado, carga integral actual ni pruebas de usuarios. Los indicadores de D10 requieren conciliación SQL antes de exponerlos. | Pendiente. |

### Resultados que se excluyen de conclusiones firmes

El ranking aeroportuario O1 de D10 muestra tasas de 93–96%, incompatibles con las tasas generales anuales, y conteos demasiado bajos para representar claramente el periodo completo. No se presenta como ranking válido. La comparación de aerolíneas por ruta-año O3 también es exploratoria hasta confirmar el filtro mínimo de 100 vuelos válidos por grupo y la ponderación aplicada. Los resultados de archivo no deben mezclar la representación mensual con la anual del mismo conjunto.

La conclusión ejecutada del modelo de cancelaciones en la celda de salida de D10 difiere del texto markdown que la sigue: la salida reporta umbral 0.16, ROC-AUC 0.5839, PR-AUC 0.0254 y F1 0.0489; el texto menciona umbral 0.360, ROC-AUC 0.5446, PR-AUC 0.0224 y tamaño de prueba distinto. Las cifras de este informe siguen la salida guardada, pero deben validarse al corregir y volver a ejecutar la notebook. [D10]

### Referencia añadida

**[D10]** Equipo del proyecto. (2026, 12 de diciembre). *02_Analisis_Datos_Parquets.ipynb* [Cuaderno Jupyter de análisis final de Parquet, indicadores descriptivos, causas, puntualidad y clasificación exploratoria de cancelaciones]. Proyecto Integrador de Análisis de Datos.


## Actualización de resultados y preparación — 12 de diciembre de 2026

La ejecución actual del ETL procesó los 131 archivos mensuales disponibles. De 67,837,552 registros de origen, 67,837,504 quedaron en `clean` y `dw_ready`, y 48 se enviaron a cuarentena. La auditoría verificó ambas conciliaciones y registró 21 duplicados exactos; octubre de 2020 continúa ausente en la fuente. [D7]

El experimento predictivo actual (RUN_ID `20261212T071301_582584Z`) usó muestras temporales de entrenamiento 2013–2021, validación 2022 y test 2023. Para O4 se seleccionó Random Forest en validación; en test obtuvo F1=0.3875, recall=0.6642 y precision=0.2735. Para O5 se seleccionó regresión logística; en test obtuvo F1=0.0435, recall=0.1835 y precision=0.0247. La baja precisión y el desbalance de clases impiden recomendar el clasificador de cancelaciones para uso operativo. [D9]

Los scripts de Docker y carga automatizan el flujo hacia PostgreSQL/Citus, pero no se localizó evidencia de una carga histórica integral sobre la versión vigente. El cargador mantiene un valor predeterminado de 67,837,175 filas, que debe ajustarse a 67,837,504 antes de ejecutar la validación completa. Tampoco se encontró dashboard publicado ni evidencia de pruebas con usuarios.

**Fuentes actualizadas:** `3-Data Preparation/02_etl.ipynb` [D7]; `3-Data Preparation/03_modelos_predictivos.ipynb` [D9]; `3-Data Preparation/04_Validacion_y_Carga_Piloto.ipynb`; `6-Deployment/run_pipeline.py`; `6-Deployment/load_data.py`; `6-Deployment/README.md`.
