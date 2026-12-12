# Fase 2 — Data Understanding

**Proyecto:** BTS On-Time Performance, 2013–2023  
**Estado de la fase:** el ETL fue ejecutado de principio a fin sobre los 131 Parquet mensuales disponibles. La auditoría registró 67,837,504 filas en `clean` y `dw_ready`, y 48 en cuarentena; los conteos concilian con las 67,837,552 filas de origen. El análisis exploratorio y el experimento predictivo se actualizaron con esta versión. Octubre de 2020 sigue ausente de la fuente.
**Fuentes revisadas:** `2-Data Understanding/01_Transformacion_CSV_Parquet.ipynb`; `2-Data Understanding/parquet_anio/`; `3-Data Preparation/02_etl.ipynb`; salidas Parquet locales; `3-Data Preparation/03_modelos_predictivos.ipynb`; `3-Data Preparation/04_Validacion_y_Carga_Piloto.ipynb`; diccionario y enunciado.

## 1. Fuente, alcance y unidad de análisis

La fuente principal es Bureau of Transportation Statistics (BTS), TranStats, tabla *Reporting Carrier On-Time Performance*. El periodo asignado cubre del 1 de enero de 2013 al 31 de diciembre de 2023. La unidad es un vuelo reportado por BTS.

El notebook de transformación selecciona **35 de las 110 columnas** de los CSV. La selección incluye calendario, aerolínea, aeropuertos, horarios programados, retrasos, cancelación/desvío, distancia, duración programada y causas. No conserva número de vuelo, horarios reales, duración real ni tiempos de taxi. Esa selección limita las validaciones y análisis que pueden realizarse con este conjunto; no es equivalente al esquema más amplio de 58 columnas de una versión anterior de `dw_ready`.

## 2. Inventario y cobertura observada

La carpeta `parquet_anio/` contiene **131 Parquet mensuales** y **67,837,552 filas** en total. El único mes calendario faltante es octubre de 2020. El notebook también escribe un Parquet anual consolidado por año; estos anuales son copias agregadas de los mensuales, no datos adicionales.

| Año | Meses | Filas raw reportadas |
|---:|---:|---:|
| 2013 | 12 | 6,369,482 |
| 2014 | 12 | 5,819,811 |
| 2015 | 12 | 5,819,079 |
| 2016 | 12 | 5,617,658 |
| 2017 | 12 | 5,674,621 |
| 2018 | 12 | 7,206,195 |
| 2019 | 12 | 7,420,037 |
| 2020 | 11 | 4,336,248 |
| 2021 | 12 | 5,995,397 |
| 2022 | 12 | 6,729,125 |
| 2023 | 12 | 6,847,899 |
| **Total** | **131** | **67,837,552** |

**Control de interpretación:** una auditoría del notebook recorre recursivamente tanto los Parquet mensuales como los anuales y reporta 135,675,104 filas, prácticamente el doble del inventario mensual. Esa cifra está duplicada por diseño de la carpeta y **no** es un conteo de vuelos. Para análisis que usen `parquet_anio/`, se debe elegir solo los mensuales o solo los anuales, nunca ambos.

## 3. Calidad de datos y límites de evidencia

El inventario y la lectura de archivos muestran 131 meses y 67,837,552 filas raw. El notebook de transformación conserva resultados antiguos de EDA, algunos calculados recorriendo ambos niveles de Parquet. Por esa razón, sus perfiles consolidados de nulos, extremos y duplicados que usan `rglob("*.parquet")` no son cifras válidas para el total histórico hasta excluir una de las dos representaciones.

La ejecución de `02_etl.ipynb` regeneró las capas para los once años presentes y produjo salidas de auditoría. Las reglas validan fechas, campos esenciales, aeropuertos, estados, cancelaciones, distancia, retrasos y duplicados exactos sobre las 35 columnas fuente. También deriva calendarios, festivos, zonas horarias y horarios programados UTC. Los conteos finales son:

| Capa local | Archivos anuales | Filas leídas | Observación |
|---|---:|---:|---|
| Raw mensual | 131 | 67,837,552 | Cobertura completa de los archivos presentes. |
| `clean` | 11 | 67,837,504 | Una partición por cada año con datos disponibles; octubre de 2020 no existe en la fuente. |
| `cuarentena` | 11 | 48 | Registros excluidos, incluyendo 21 duplicados exactos. |
| `dw_ready` | 11 | 67,837,504 | Coincide con `clean`; salida analítica generada desde esta capa. |

La ejecución actual satisface `raw = clean + cuarentena` (67,837,552 = 67,837,504 + 48) y `clean = dw_ready`. Las validaciones reportan cero fechas nulas, rutas con origen y destino iguales, vuelos simultáneamente cancelados/desviados, códigos de cancelación incoherentes, aeropuertos sin zona horaria, festivos sin clasificar y llegadas programadas previas a la salida. Se pusieron en cuarentena 21 duplicados exactos; los 27 registros restantes se excluyeron por otras reglas de calidad documentadas en el ETL.

Reglas de lectura que se mantienen:

- Los nulos de causas, código de cancelación y campos de llegada pueden ser estructurales; no deben convertirse automáticamente en cero.
- `2400` se interpreta como `00:00`; el cambio de fecha requiere una regla explícita.
- Los valores extremos de retraso no se eliminan solo por superar un umbral estadístico.
- La deduplicación nueva es exacta sobre las 35 columnas disponibles. No identifica duplicados operativos que difieran en algún campo; además, la ausencia del número de vuelo impide formar una clave operativa fiable.
- Falta octubre de 2020; cualquier comparación anual que use 2020 debe declararlo como año de once meses.

## 4. Hallazgos exploratorios previos

La auditoría de calidad corresponde a una ejecución actual sobre los 131 Parquet mensuales. Los indicadores anuales, patrones por calendario y comparaciones de aerolíneas provienen de los análisis exploratorios previos; el experimento predictivo sí se ejecutó sobre el `dw_ready` regenerado. Se distinguen estos alcances para no presentar los resultados descriptivos como recalculados sobre `clean`.

La serie anual exploratoria sitúa K1 entre 9.94% (2020, once meses) y 21.85% (2014); para 2022 reporta 21.08% y para 2023 20.56%. Estos indicadores se calcularon antes de aplicar la cuarentena actual, por lo que se presentan como antecedentes descriptivos y no como cifras reconciliadas con `clean`. Deben interpretarse considerando la ausencia de octubre de 2020 y los límites de las variables seleccionadas. El ranking aeroportuario sigue descartado: produjo tasas de 93–96% incompatibles con los agregados generales.

## 5. Diccionario y variables disponibles

El diccionario actual describe campos BTS; debe indicar explícitamente qué columnas quedan en la selección de 35, las derivaciones añadidas por ETL y los atributos ausentes. La nueva capa no trae mediciones meteorológicas externas: `WeatherDelay` representa minutos de retraso atribuidos a meteorología. Tampoco incorpora coordenadas aeroportuarias.

La versión antigua de `dw_ready` reportaba 58 columnas, zonas horarias, tiempos reales, campos derivados y 21 aerolíneas/396 aeropuertos con correspondencia en Lookup, aunque sin coordenadas. Esos atributos pertenecen a otra generación del dataset y no deben describirse como disponibles en la nueva salida sin verificar el esquema físico actual.

## 6. Limitaciones y recomendaciones para trabajo futuro

- Mantener versionados los Parquet fuente, las capas transformadas y el identificador de ejecución para conservar trazabilidad.
- Completar el análisis de horarios UTC y cruce de medianoche antes de interpretar los desfases como errores operativos.
- Integrar coordenadas aeroportuarias verificadas si se mantiene el requisito de mapa.
- Recalcular los rankings de O1 y aplicar el mínimo de 100 vuelos válidos por grupo.
- Evaluar la estabilidad interanual de O2 y documentar la ponderación y cobertura de O3.
- Mantener visible que 2020 contiene once meses y que el conjunto actual no incluye horarios reales ni número de vuelo.

## Referencias de evidencia

- **[D6]** `2-Data Understanding/01_Transformacion_CSV_Parquet.ipynb`, selección de columnas, transformación mensual/anual y outputs de inventario/EDA. El conteo duplicado de 135,675,104 proviene de recorrer ambos niveles de archivos.
- **[D7]** `3-Data Preparation/02_etl.ipynb`, flujo ETL ejecutado y auditado; 67,837,504 filas limpias, 48 en cuarentena y 67,837,504 en `dw_ready`.
- **[D8]** Auditoría de solo lectura de las capas Parquet locales realizada el 12-dic-2026; sus conteos coinciden con los outputs guardados de la ejecución ETL [D7].
- **[D1]** `3-Data Preparation/04_Validacion_y_Carga_Piloto.ipynb`, outputs de una generación anterior de `dw_ready` (67,837,175 filas, 58 columnas, 11 particiones); evidencia histórica que no describe automáticamente las capas recién regeneradas.

## Actualización final del análisis exploratorio — 12 de diciembre de 2026

El notebook [D10] `02_Analisis_Datos_Parquets.ipynb` aporta la lectura descriptiva final de los Parquet fuente. Su inventario mensual es 131 archivos y 67,837,552 filas; falta octubre de 2020. El perfil de análisis reporta 21 copias duplicadas exactas adicionales repartidas en 13 archivos, junto con otras anomalías de datos. Estas cifras describen la exploración de origen y no sustituyen la conciliación del ETL [D7], que conserva 67,837,504 filas y envía 48 a cuarentena.

Entre los vuelos operados con retraso informado, `ArrDelay` tiene media de 4.70 minutos, mediana de −6 y percentil 90 de 36 minutos; 62.48% llegó antes de la hora programada y 18.83% registró al menos 15 minutos de retraso. La tasa agregada de retraso de al menos 15 minutos es mayor en junio (23.49%), julio (22.67%) y diciembre (21.09%); por día, viernes (20.53%) y jueves (20.36%); por hora programada, los máximos se sitúan entre 18:00 y 20:00 (alrededor de 26%). Son asociaciones descriptivas agregadas, no evidencia causal ni de estabilidad año a año. [D10]

La puntualidad global es 81.17% si el denominador incluye solo vuelos válidos y 79.35% si cancelaciones y desvíos se consideran incumplimientos; la brecha es 1.82 puntos porcentuales. En 2020, año incompleto de once meses, la puntualidad entre vuelos operados fue 90.06%, frente a 84.12% penalizada, con una brecha de 5.94 puntos y una tasa de cancelación de 6.44%. El aumento debe leerse junto con la interrupción operacional y la falta de octubre. [D10]

**Salvedades de calidad analítica:** el ranking O1 reporta aproximadamente 94–96% de retrasos en destinos con solo 32–48 mil vuelos válidos a lo largo del periodo, incompatible con las tasas anuales globales de 9.94–21.85%; se excluye como hallazgo confirmado. En O3, las diferencias de aerolínea por ruta-año son exploratorias porque falta confirmar que se aplicó el mínimo de 100 vuelos válidos por grupo y cómo se ponderaron los promedios. El análisis recursivo de carpetas puede incluir simultáneamente archivos mensuales y anuales; no se deben sumar ambas representaciones. [D10]

**[D10]** Equipo del proyecto. (2026, 12 de diciembre). *02_Analisis_Datos_Parquets.ipynb* [Cuaderno Jupyter de análisis descriptivo, KPIs, causas, puntualidad y clasificación exploratoria de cancelaciones]. Proyecto Integrador de Análisis de Datos.
