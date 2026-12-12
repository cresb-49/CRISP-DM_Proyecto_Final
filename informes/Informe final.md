# Proyecto Integrador de Análisis de Datos

## Análisis de puntualidad y operaciones aéreas en Estados Unidos, 2013–2023

**Curso:** Introducción al Análisis de Datos  
**Institución:** Ingeniería para la Industria con Especialidad en Ciencias de la Computación  
**Integrantes:** Carlos Benjamin Pac Flores; Fernando Rubén Ocaña Ixcot; Pedro Ricardo Gordillo González; Carlos Alexis Ovalle De León; Randy Marcelino Sum Coyoy; Mario Alejandro Cano Almengor  
**Docente:** No indicado en los archivos revisados  
**Fecha:** Guatemala, diciembre de 2026

> **Actualización al 12 de diciembre de 2026.** Los resultados EDA, predictivos y de carga PostgreSQL que siguen se obtuvieron sobre generaciones anteriores de los datos. Se añadió un nuevo flujo de transformación con selección de 35 campos, pero las salidas locales actuales están incompletas y mezclan particiones de distintas generaciones. Por ello, los resultados anteriores se conservan como antecedentes y no se presentan como validados sobre la preparación vigente. El dashboard y las pruebas con usuarios siguen sin evidencia.

## Documentos auditables que sustentan este informe

Cada fase tiene su archivo de trabajo con fuentes revisadas, evidencia, decisiones y pendientes:

| Fase | Documento fuente |
|---|---|
| Business Understanding | [01 Business Understanding.md](01%20Business%20Understanding.md) |
| Data Understanding | [02 Data Understanding.md](02%20Data%20Understanding.md) |
| Data Preparation | [03 Data Preparation.md](03%20Data%20Preparation.md) |
| Modeling | [04 Modeling.md](04%20Modeling.md) |
| Evaluation | [05 Evaluation.md](05%20Evaluation.md) |
| Deployment | [06 Deployment.md](06%20Deployment.md) |

## Resumen ejecutivo

Este proyecto desarrolla una solución analítica para estudiar la puntualidad de los vuelos comerciales de Estados Unidos reportados por el Bureau of Transportation Statistics (BTS). El trabajo cubre el periodo 2013–2023 y parte de la necesidad de integrar archivos mensuales independientes. La transformación vigente selecciona 35 de las 110 columnas fuente; una generación anterior de los modelos dimensionales y predictivos utilizó un esquema distinto, por lo que sus resultados deben tratarse como antecedentes hasta una nueva conciliación.

La fuente local contiene 131 Parquet mensuales y 67,837,552 filas; falta octubre de 2020. Una auditoría que suma mensuales y anuales duplica el inventario y no debe citarse. En los directorios de preparación actuales se encontraron 61,108,386 filas `clean` en diez años, 41 filas en cuarentena de esos mismos años y un `dw_ready` de 67,837,518 filas que conserva 2022 pese a no haber salida `clean` de ese año. Las capas no concilian. Los indicadores y resultados predictivos presentados en secciones posteriores proceden de ejecuciones anteriores, no de esta salida parcial.

El análisis anterior sugiere diferencias entre aerolíneas en rutas y años compartidos, pero requiere recalcularse sobre una versión reconciliada. La carga de 67,837,175 registros en PostgreSQL está documentada para una generación previa del dataset y no se ha vuelto a validar contra las salidas actuales. El ranking aeroportuario sigue descartado por tasas incompatibles con los agregados generales. No se localizaron pruebas de usuarios ni dashboard publicado.

## 1. Introducción

La puntualidad del transporte aéreo influye en la coordinación de las operaciones, la planificación de recursos y la experiencia de los pasajeros. Los registros de BTS ofrecen información histórica sobre horarios programados y reales, aerolíneas, aeropuertos, retrasos, cancelaciones, desvíos y causas de demora. Su volumen y estructura requieren procesos de integración y reglas consistentes antes de comparar segmentos.

El proyecto analiza la tabla histórica Reporting Carrier On-Time Performance para los años 2013 a 2023. El problema de negocio planteado consiste en que los archivos mensuales aislados no proporcionan por sí solos una vista histórica consolidada ni indicadores comparables para priorizar aeropuertos, periodos o aerolíneas. La solución propuesta combina preparación reproducible, un modelo dimensional y visualización interactiva; también plantea evaluar modelos de clasificación para anticipar eventos operativos.

### 1.1 Objetivo general

Desarrollar una solución analítica integral y reproducible, basada en los registros de vuelos reportados por BTS entre 2013 y 2023, para identificar patrones temporales y geográficos de puntualidad, evaluar el desempeño de las aerolíneas y apoyar la priorización operativa mediante un modelo dimensional, indicadores estandarizados y un dashboard interactivo.

### 1.2 Objetivos específicos

1. **O1 — Priorización aeroportuaria:** identificar aeropuertos con mayor incidencia y severidad de retrasos de llegada, considerando tasa, volumen y duración.
2. **O2 — Patrones temporales:** analizar la recurrencia de retrasos por año, mes, día de la semana y hora programada.
3. **O3 — Comparación de aerolíneas:** comparar la puntualidad de aerolíneas que operaron las mismas rutas en los mismos años.
4. **O4 — Clasificación preventiva del riesgo:** evaluar si se puede clasificar un retraso de llegada de al menos 15 minutos usando información disponible antes de la salida programada.
5. **O5 — Riesgo de cancelación:** evaluar si los datos disponibles antes de la salida programada permiten clasificar la cancelación de un vuelo y superar una regla de referencia.

> La formulación de O4 no es consistente en todos los apartados del Business Understanding: el alcance analítico lo define como clasificación de retrasos, mientras que un requerimiento vincula O4 con clima/geografía. Se conserva aquí la definición explícita de clasificación preventiva y se deja el análisis de causas como análisis descriptivo complementario. El equipo debe ratificarlo antes de cerrar la versión de entrega.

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

Los archivos locales actuales no acreditan una salida final completa: `clean` y `cuarentena` carecen de 2022, mientras que `dw_ready` contiene una partición 2022 y suma 67,837,518 filas. Las conciliaciones `raw = clean + cuarentena` y `clean = dw_ready` no se cumplen con el inventario presente. Los estados y conteos de la generación anterior (67,837,175 filas) quedan como evidencia histórica [D1], no como descripción de la nueva preparación. **[D7, D8]**

### 3.2 Variables y definiciones operativas

El diccionario del proyecto documenta variables de periodo, aerolínea, origen/destino, desempeño de salida/llegada, cancelaciones/desvíos, resumen de vuelo, causas de retraso y retornos a puerta. Los identificadores y códigos se tratan como categorías; los retrasos se expresan en minutos y la distancia en millas. Las horas de origen vienen como `HHMM`; BTS utiliza `2400` para representar medianoche.

Para los indicadores de puntualidad, el proyecto define:

- **Vuelos válidos (V):** `Cancelled = 0`, `Diverted = 0` y retraso de llegada informado.
- **Vuelo retrasado (R):** vuelo válido con retraso de llegada de al menos 15 minutos.
- **Vuelo puntual (P):** vuelo válido con retraso inferior a 15 minutos.
- **Vuelos elegibles para estado (E):** registros con indicadores válidos de cancelación y desvío.

Los vuelos cancelados y desviados se mantienen como estados independientes; no se incorporan a la tasa de retraso de llegada cuando no existe llegada al destino programado.

### 3.3 Calidad y hallazgos exploratorios

Los indicadores y figuras EDA que siguen proceden de análisis anteriores. Se conservan para mostrar la evidencia exploratoria disponible, pero no se han recalculado sobre las capas locales nuevas, que aún no están completas ni reconciliadas. Las conclusiones y gráficas deben actualizarse después de fijar la versión final de los datos.

La exploración encontró que muchos nulos son estructurales: los campos de llegada no aplican a vuelos cancelados o desviados, el código de cancelación solo aplica a vuelos cancelados y las causas de demora no se informan para vuelos sin retraso de al menos 15 minutos. Por ello, un nulo no se sustituye automáticamente por cero.

La distribución de faltantes está dominada por campos que dependen del estado del vuelo o por causas no aplicables a todos los casos. Esta gráfica sirve como panorama general; los 972 registros con retrasos incompletos fuera de los casos explicados se analizan por separado y no deben confundirse con todos los nulos estructurales.

![Cantidad de valores nulos por variable](figuras/faltantes_por_variable.png)

*Figura 1. Conteo de valores nulos de las variables examinadas en el EDA. Los faltantes en código de cancelación y causas son en gran parte estructurales; no representan por sí solos errores de calidad.*


El notebook de calidad reporta cinco vuelos normales con datos de llegada incompletos y 350 vuelos de 9E en mayo de 2018 con campos de llegada inconsistentes. También identifica cuatro vuelos con retraso igual o superior a 15 minutos sin causas completas, trece filas con cancelación y desvío simultáneos y cuatro registros repetidos según la clave compuesta de vuelo utilizada. Los valores extremos se conservan cuando son plausibles; se proponen validaciones para valores imposibles y revisión de tiempos de rodaje extremos.

Las fechas `Year`, `Month` y `DayOfWeek` se reportan consistentes con `FlightDate`. Las horas imposibles no convertibles fueron cero en la revisión. `2400` se interpreta como `00:00`; el ajuste de fecha al cruzar zonas horarias requiere tratarse por separado.

La versión anterior de 58 columnas reportó cobertura de Lookup para 21 aerolíneas y 396 aeropuertos, pero coordenadas nulas para los 396. La transformación actual de 35 campos no incorpora coordenadas y no se ha demostrado que herede esos atributos de Lookup. El mapa geográfico continúa pendiente. **[D1, D7]**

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

El flujo nuevo toma 131 Parquet mensuales producidos a partir de CSV, con 35 columnas. Convierte fechas, horas e indicadores a tipos apropiados, conserva la ruta del archivo, aplica validaciones y separa filas limpias de las que tienen motivo de cuarentena. El código también deriva calendario, feriados, zonas horarias y horarios programados UTC. Los valores vacíos pasan a nulos; las causas estructuralmente ausentes no se imputan. Las celdas del notebook nuevo no guardan outputs de ejecución completa. **[D6, D7]**

Una lectura directa de los artefactos locales encontró 61,108,386 filas en diez particiones `clean`, 41 en diez particiones `cuarentena` y 67,837,518 en once particiones `dw_ready`. La partición 2022 falta en las dos primeras capas pero permanece en la tercera, por lo que la conciliación falla. Estas salidas no constituyen una entrega limpia ni una recarga verificada de PostgreSQL. **[D8]**

### 4.2 Resultado de preparación y validación de versiones

Hay resultados previos de otra generación, además de los archivos locales incompletos que se encontraron en esta revisión:

| Artefacto | Filas reportadas | Observación |
|---|---:|---|
| Fuente raw | 67,837,552 | Conteo consolidado en el notebook ETL. |
| `clean` + `cuarentena` actuales | 61,108,427 | Diez años; falta la partición 2022. |
| `dw_ready` local actual | 67,837,518 | Once años, pero 2022 no coincide con `clean`; mezcla de versiones. |
| `dw_ready` de ejecución anterior | 67,837,175 | 11 particiones y 58 columnas, documentadas en outputs antiguos [D1]. |

El nuevo notebook `02_etl.ipynb` no conserva outputs de ejecución completa. Las capas locales no cumplen `raw = clean + cuarentena` ni `clean = dw_ready`; por tanto, no existe una cifra final vigente para el dataset procesado. La generación histórica de 67,837,175 filas y 58 columnas se conserva solo como antecedente. **[D1, D7, D8]**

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

El esquema `fact_flights` se creó en PostgreSQL con 38 columnas y granularidad de una operación individual reportada por BTS, incluyendo vuelos cancelados y desviados. Se relaciona con dimensiones de fecha (12 columnas), aerolínea (3) y aeropuerto (10); el aeropuerto se usa en los roles de origen y destino. Las dimensiones contienen 4,017 fechas, 21 aerolíneas y 396 aeropuertos, con claves foráneas declaradas y dimensiones sin duplicados. **[D1]**

El notebook documenta un piloto de enero de 2013 y una carga histórica posterior de 67,837,175 filas [D1, D4], ambas referidas a una generación anterior del modelo. No se ha demostrado que el ETL nuevo, con sus 35 campos, se haya conciliado con el DDL o cargado a PostgreSQL. Las coordenadas de los 396 aeropuertos continúan sin evidencia de integración.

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

Para O4 se seleccionó Random Forest (F1=0.3912; recall=0.6573; precision=0.2785). En 196,847 casos de test, clasificó correctamente 27,437 retrasos y generó 71,076 falsas alarmas; dejó 14,308 retrasos sin detectar. El árbol obtuvo mayor recall (0.6818), mientras que regresión logística tuvo F1 próximo (0.3892). La baseline tuvo accuracy 0.7879, pero recall y F1 iguales a cero, por lo que accuracy no es una medida suficiente.

Para O5 se seleccionó regresión logística (F1=0.0434; recall=0.1313; precision=0.0260). De 200,000 casos de test, detectó 349 de 2,658 cancelaciones y produjo 13,089 falsas alarmas; dejó 2,309 cancelaciones sin detectar. El árbol alcanzó mayor recall (0.4722), pero con precision de 0.0166 y 74,485 falsas alarmas. La baseline obtuvo accuracy 0.9867 al predecir no cancelación para todos los casos, sin detectar una sola cancelación.

En consecuencia, el modelo de retrasos tiene capacidad discriminativa modesta y requiere definir el costo aceptable de alertas falsas. El modelo de cancelaciones no es apto para activar decisiones operativas en su estado actual. Los scores no son probabilidades calibradas, el test es una muestra y no se evaluó el efecto de una intervención real. [D2]

![Curvas precisión–recall para retraso de llegada en la prueba 2023](figuras/modelo_test_2023_1.png)

*Figura 6. Curvas precisión–recall de los candidatos para O4. El árbol tiene AP ligeramente mayor, mientras Random Forest fue elegido por F1 en validación y obtuvo el mejor F1/ROC-AUC en test.*

![Curvas precisión–recall para cancelaciones en la prueba 2023](figuras/modelo_test_2023_2.png)

*Figura 7. Curvas precisión–recall para O5. Los candidatos quedan próximos a la prevalencia de 1.33%, evidencia visual de una capacidad de ranking limitada.*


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

La solución prevista consiste en publicar un dashboard en Looker Studio conectado al modelo dimensional, con seis vistas: puntualidad por aerolínea, mapa geográfico por aeropuerto, distribución de retrasos, comparación programado vs. real, rankings y filtros por fecha, aerolínea y aeropuerto. El enunciado también solicita repositorio GitHub, manual técnico, uso de contenedores y una presentación de 10–15 minutos.

PostgreSQL tiene evidencia de una carga histórica anterior, pero no se ha cargado o validado allí el nuevo `dw_ready` local. No se localizaron enlace al dashboard, pruebas de usuario ni manual operativo completo. El mapa sigue pendiente porque no se han incorporado coordenadas verificadas. Antes de publicar, se debe cerrar el ETL, recargar la versión aprobada y conciliar los KPIs contra SQL.

## 8. Conclusiones y recomendaciones

La revisión confirma que BTS ofrece una base amplia para estudiar puntualidad y que el equipo ha documentado reglas útiles para interpretar faltantes y validar campos. Sin embargo, la preparación más reciente está incompleta y los indicadores, modelos y carga PostgreSQL que se reportan más adelante corresponden a generaciones previas. Las tasas anuales, diferencias temporales y comparaciones entre aerolíneas deben recalcularse cuando exista un dataset conciliado.

La evidencia no permite todavía afirmar que el ranking aeroportuario sea válido ni que los modelos hayan superado criterios operativos, pues estos no fijan umbrales de desempeño. El dashboard y la validación con usuarios tampoco están demostrados. O4 cuenta con resultados exploratorios; O5 presenta precisión insuficiente para operación.

1. **Completar y fijar una versión de datos:** regenerar las 11 particiones, evitar mezclar salidas antiguas, verificar `raw = clean + cuarentena` y `clean = dw_ready`, y documentar la ausencia de octubre de 2020.
2. **Recalcular prioridades aeroportuarias:** usar el dataset limpio, validar tasas y tamaños muestrales y confirmar las métricas en SQL antes de fijar un ranking o recomendar una intervención.
3. **Completar evaluación predictiva y de usuario:** acordar umbrales y costos de errores para O4/O5; mejorar el modelo de cancelación antes de considerar alertas; validar el dashboard y sus KPIs con usuarios.

Estas recomendaciones son acciones para completar y validar el proyecto; no representan beneficios operativos ya observados.

## Referencias

**Nota de referencia [D1].** Las cifras nuevas de validación de Parquet, catálogos, dimensiones y carga piloto se extrajeron de los outputs guardados en `3-Data Preparation/Untitled0.ipynb` (celdas 8–27, 29–55 y 76–95), que declara como fuente `dw_ready_parquet.rar`. Se revisaron los outputs documentados; el archivo de 2.5 GB no se volvió a extraer ni procesar en esta actualización. La carga piloto corresponde a enero de 2013 y no representa el periodo completo.

Bureau of Transportation Statistics. (2024). *TranStats Data Library*. U.S. Department of Transportation. https://www.transtats.bts.gov/

**[D1] Equipo del proyecto.** (2026, 10 de diciembre). *Untitled0.ipynb* [Cuaderno Jupyter de preparación de datos, outputs de validación y carga piloto]. Proyecto Integrador de Análisis de Datos. Archivo asociado: `3-Data Preparation/dw_ready_parquet.rar`.

Han, J., Kamber, M., & Pei, J. (2022). *Data mining: Concepts and techniques* (4th ed.). Morgan Kaufmann.

Kimball, R., & Ross, M. (2013). *The data warehouse toolkit: The definitive guide to dimensional modeling* (3rd ed.). Wiley.

Larose, D. T., & Larose, C. D. (2019). *Discovering knowledge in data: An introduction to data mining* (3rd ed.). Wiley.

Sharma, S. (2021). *Data engineering with Python*. Packt Publishing.

## Anexos sugeridos para la versión de entrega

- Diccionario de datos actualizado con las variables realmente empleadas.
- Inventario mensual y resumen de calidad con conteos conciliados.
- Canvas Data Product consolidado a diez categorías.
- Diagrama estrella físico y scripts de creación/carga.
- Tablas completas de métricas, rankings y comparación de modelos.
- Matrices de confusión y conciliación SQL vs. dashboard.
- Capturas legibles del dashboard y evidencia de pruebas con usuarios.
- Manual de instalación y presentación final.


## Resultados registrados el 11 de diciembre de 2026 (versión anterior)

> Esta sección conserva resultados de ejecuciones anteriores. Su estado frente al ETL actual se actualiza en “Revisión de preparación de datos — 12 de diciembre de 2026”.

### Modelos predictivos O4 y O5

Se compararon baseline, regresión logística, árbol de decisión y Random Forest con particiones temporales: entrenamiento 2013–2021, validación 2022 y test 2023. Los umbrales se fijaron usando validación y permanecieron congelados para el test. Las transformaciones se ajustaron solo con entrenamiento. El experimento usó muestras de 600,000 filas de train, 150,000 de validación y 200,000 de test; tras excluir casos no elegibles, el conjunto de retraso tuvo 196,847 filas en test. [D2]

| Objetivo/modelo | Precisión | Recall | F1 | ROC-AUC | AP | TP / FP / FN |
|---|---:|---:|---:|---:|---:|---:|
| O4 Retraso ≥15 min — Random Forest | 0.2785 | 0.6573 | 0.3912 | 0.6361 | 0.2979 | 27,437 / 71,076 / 14,308 |
| O5 Cancelación — Regresión logística | 0.0260 | 0.1313 | 0.0434 | 0.6181 | 0.0202 | 349 / 13,089 / 2,309 |

El modelo de retrasos detecta una proporción útil de positivos para análisis exploratorio, pero produce numerosas alertas falsas. El modelo de cancelaciones detecta pocos positivos y su precisión es muy baja; no se recomienda usarlo para decisiones operativas. En ambos casos, el accuracy de baseline es engañoso por el desbalance de clases. Los scores no son probabilidades calibradas y no se ha medido el efecto de una intervención real.

### Actualización del análisis de faltantes

El EDA actualizado identifica 972 vuelos con faltantes de retraso no explicados por cancelación o desvío: 967 pertenecen a 9E en mayo de 2018 y cinco a otros casos. En los 967 de 9E, 634 carecen de retraso de salida y 350 de llegada, con 17 registros compartidos. No se imputan ni eliminan sin investigación adicional. Se observaron además 186 nulos en `CRSElapsedTime`, asociados a cancelaciones (173) y desvíos (13), sin nulos entre vuelos válidos. [D3]

### Actualización de carga dimensional

La ejecución del pipeline en PostgreSQL registra los 131 meses existentes y 67,837,175 vuelos cargados, 100% del inventario disponible y cero pendientes. Octubre de 2020 no existe en los insumos, por lo que no se afirma cobertura de los 132 meses calendario. La base reporta 13 GB incluyendo índices y 928 MB de WAL. [D4]

### Referencias de evidencia incorporadas

- **[D2]** `3-Data Preparation/10_modelos_predictivos_BTS_prediccion.ipynb`, RUN_ID `20261211T073650_883646Z`, celdas 11–20; contiene muestreo, validación, test, matrices y limitaciones.
- **[D3]** `2-Data Understanding/ALEXIS_Analisis_Datos_Parquets.ipynb` y `proyectoAnalisis.ipynb`; EDA histórico. No equivale a un recálculo sobre el ETL actual.
- **[D4]** `3-Data Preparation/Untitled0.ipynb`, celdas 97–102; optimización y carga histórica dimensional.
- **[D1]** `3-Data Preparation/Untitled0.ipynb`, celdas 8–55; evidencia anterior de estructura, estados, esquema y controles de `dw_ready`.
- **[D5]** `1-Bussines Understandig/Bussines Understandig.docx`, versión actualizada; formulación de objetivos y criterios de aceptación revisados.
- **[D3]** `2-Data Understanding/ALEXIS_Analisis_Datos_Parquets.ipynb` y `proyectoAnalisis.ipynb`; EDA y gráficas históricas.
- **[D2]** `3-Data Preparation/10_modelos_predictivos_BTS_prediccion.ipynb`, RUN_ID `20261211T073650_883646Z`; curvas precisión–recall del experimento anterior.


### Resultados comparativos de los modelos

A continuación se comparan los candidatos sobre test 2023. La métrica AP (average precision) resulta informativa ante el desbalance de clases.

#### O4 — Retraso de llegada ≥15 minutos

| Modelo | Accuracy | Precision | Recall | F1 | ROC-AUC | AP |
|---|---:|---:|---:|---:|---:|---:|
| Baseline | 0.7879 | 0.0000 | 0.0000 | 0.0000 | 0.5000 | 0.2121 |
| Regresión logística | 0.5701 | 0.2785 | 0.6460 | 0.3892 | 0.6257 | 0.2915 |
| Árbol de decisión | 0.5373 | 0.2679 | 0.6818 | 0.3846 | 0.6262 | **0.2982** |
| Random Forest (seleccionado) | 0.5662 | 0.2785 | 0.6573 | **0.3912** | **0.6361** | 0.2979 |

La matriz de confusión del Random Forest seleccionado es: TN 84,026; FP 71,076; FN 14,308; TP 27,437. El modelo detecta aproximadamente dos de cada tres retrasos, pero menos de tres de cada diez alertas corresponden a un retraso real.

#### O5 — Cancelación

| Modelo | Accuracy | Precision | Recall | F1 | ROC-AUC | AP |
|---|---:|---:|---:|---:|---:|---:|
| Baseline | **0.9867** | 0.0000 | 0.0000 | 0.0000 | 0.5000 | 0.0133 |
| Regresión logística (seleccionado) | 0.9230 | **0.0260** | 0.1313 | **0.0434** | **0.6181** | **0.0202** |
| Árbol de decisión | 0.6206 | 0.0166 | **0.4722** | 0.0320 | 0.5743 | 0.0171 |
| Random Forest | 0.8679 | 0.0226 | 0.2118 | 0.0409 | 0.6017 | 0.0192 |

La matriz de confusión de la regresión logística seleccionada es: TN 184,253; FP 13,089; FN 2,309; TP 349. Su precisión baja significa que la gran mayoría de alertas emitidas no corresponden a cancelaciones; no se recomienda desplegarlo como alerta operativa en su forma actual.

Las curvas precisión–recall incluidas a continuación permiten comparar el comportamiento a distintos umbrales. Para retrasos, los candidatos superan moderadamente la prevalencia; para cancelaciones, las curvas se mantienen cerca de la prevalencia de 1.33%.

## Revisión de preparación de datos — 12 de diciembre de 2026

Esta revisión actualiza el estado de datos y preparación descrito en las secciones anteriores. No modifica las métricas O4/O5 porque el nuevo ETL aún no se ha ejecutado de forma completa ni conciliado con los modelos.

- La transformación selecciona **35 columnas de 110** y genera Parquet mensuales y anuales. Los 131 archivos mensuales suman 67,837,552 filas; falta octubre de 2020. El notebook de EDA recorre ambas representaciones y por ello duplica el total a 135,675,104; ese valor se descarta.
- Los directorios locales `clean/` y `cuarentena/` contienen diez años, sin 2022: 61,108,386 y 41 filas, respectivamente. `dw_ready/` contiene once años y 67,837,518 filas, pero su partición 2022 no tiene contraparte actual en `clean`. La suma actual de `clean` y cuarentena es 61,108,427.
- El ETL nuevo define controles de fechas/calendario, campos esenciales, rutas, distancias, cancelaciones, duraciones, flags de 15 minutos y duplicados exactos. No conserva outputs de ejecución completa. En el estado local no se cumplen `raw = clean + cuarentena` ni `clean = dw_ready`.
- La carga PostgreSQL de 67,837,175 filas documentada el 11 de diciembre corresponde a una versión anterior de `dw_ready` con 58 columnas. No hay evidencia de que se haya cargado o validado la nueva versión de 35 campos.
- Los indicadores EDA, la comparación por aerolínea y los modelos temporales reportados en este informe son resultados de ejecuciones anteriores. Se mantienen como antecedentes; hace falta recalcularlos sobre una versión reconciliada.

El diagrama de flujo de la nueva preparación aparece en [03 Data Preparation.md](03%20Data%20Preparation.md). Se reutilizan las gráficas existentes solo como registro de resultados anteriores; no se generó una gráfica nueva a partir de conteos que mezclan generaciones. Las curvas precisión–recall siguen describiendo la ejecución predictiva identificada por su RUN_ID, no una reevaluación de la salida reciente.

**Referencias nuevas:** [D6] `2-Data Understanding/01_Transformacion_CSV_Parquet.ipynb`; [D7] `3-Data Preparation/02_etl.ipynb` (código sin outputs de corrida completa); [D8] conteo de solo lectura de los Parquet locales realizado el 12-dic-2026. Estas referencias actualizan el estado de preparación; la ejecución histórica [D1]/[D4] se conserva como evidencia de otra versión.
