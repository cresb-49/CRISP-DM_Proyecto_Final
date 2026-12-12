# Fase 2 — Data Understanding

**Proyecto:** BTS On-Time Performance, 2013–2023  
**Estado:** EDA y reglas iniciales documentadas; se incorporó la validación del Parquet preparado y se aclaró el conteo de la versión `dw_ready`. Persisten diferencias con el resultado del ETL anterior y hallazgos UTC por revisar.  
**Fuentes examinadas:** `2-Data Understanding/Diccionario de datos.md`; `3-Data Preparation/01_exploracion_calidad_v2.ipynb`; `3-Data Preparation/02_etl.ipynb`; `3-Data Preparation/Untitled0.ipynb`; `3-Data Preparation/dw_ready_parquet.rar` (inventario/listado, sin extraer de nuevo); `Data Sets/Analisis_Datos_Parquets.ipynb`; `Data Sets/ALEXIS_Analisis_Datos_Parquets.ipynb`; enunciado.

## 1. Fuente y alcance

- **Fuente principal:** Bureau of Transportation Statistics (BTS), TranStats, tabla Reporting Carrier On-Time Performance.
- **Periodo asignado:** 1 de enero de 2013 al 31 de diciembre de 2023 (Grupo 5 según el enunciado).
- **Categorías de campos:** tiempo, aerolínea, origen/destino, desempeño de salida/llegada, cancelaciones/desvíos, resumen de vuelo, causas de demora y retorno a puerta.
- **Selección:** 41 variables de las 110 originales más `archivo_origen` como trazabilidad local.
- **Unidad de análisis:** vuelo individual reportado. El diccionario define `Flights` como conteo y pide validar el valor 1.

## 2. Inventario y cobertura

Los notebooks documentan 131 archivos mensuales disponibles de los 132 esperados; falta octubre de 2020. Una lectura consolidada informa 67,837,552 registros raw. Antes de publicar el conteo oficial, confirmar por año y mes que los mismos archivos se usaron en EDA y ETL, y que el criterio de deduplicación es consistente.

| Año | Meses reportados en notebook ETL | Total filas reportadas |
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

> Los conteos mostrados provienen de la tabla de inventario del notebook ETL. El notebook más reciente `Untitled0.ipynb` informa 67,837,175 filas en `dw_ready`; ese total coincide con las filas clasificadas como válidas/sin error en la tabla de validación anterior y equivale a 67,837,552 raw menos 377 en cuarentena. La salida guardada del ETL anterior reportaba clean=67,837,176 y cuarentena=376. Para el análisis del conjunto preparado se adopta **67,837,175** como conteo observado en `dw_ready`; la diferencia de una fila frente al artefacto anterior queda como discrepancia de versión que debe quedar resuelta en la documentación de liberación.

## 2.1 Validación del conjunto preparado `dw_ready`

El notebook más reciente examina once archivos Parquet, uno por año, con un total de **67,837,175 registros** y 58 columnas. Los once archivos presentan el mismo esquema. En el control mensual hay **131 combinaciones año-mes**, falta octubre de 2020, y se reportan **cero** filas con `Flights` distinto de 1 o claves básicas inválidas (fecha, aerolínea o IDs de aeropuerto).

La distribución de estado que calcula el notebook sobre el conjunto preparado es:

| Estado | Registros |
|---|---:|
| Válido (`Cancelled=0`, `Diverted=0`) | 66,312,441 |
| Cancelado | 1,364,347 |
| Desviado | 160,387 |
| **Total** | **67,837,175** |

La tabla validada tiene columnas de calendario, identificadores y nombres de aerolínea/aeropuertos, zonas horarias local y UTC, horarios programados/reales, retrasos e indicadores, categoría y estado de vuelo, distancia, causas y archivo de origen. Se incluyen campos derivados como `categoria_retraso`, `estado_vuelo`, `crs_dep_utc`, `dep_utc`, `crs_arr_utc` y `arr_utc`.

## 2.2 Catálogos y cobertura de dimensiones

El notebook cargó catálogos BTS con 1,780 códigos de aerolínea y 6,918 IDs de aeropuerto, sin códigos duplicados ni descripciones vacías. En el conjunto `dw_ready` aparecen 21 aerolíneas y 396 aeropuertos; el cruce con los catálogos reporta 100% de correspondencia y cero IDs sin Lookup.

Una diferencia importante para los requerimientos analíticos es que los 396 aeropuertos tienen `latitud` y `longitud` nulas en la dimensión construida. Por tanto, el catálogo resuelve códigos y nombres, pero **no deja listas las coordenadas para el mapa geográfico**. Se debe integrar una fuente de coordenadas y validar su cobertura antes de afirmar que el componente cartográfico está habilitado.

El notebook detecta una variación histórica de descripción para el ID 12544 (código `USA`, ciudad `Concord, NC` / `CONCORD, NC`) y cero conflictos en la fecha máxima reportada por aeropuerto. La normalización de ese caso debe registrarse en la regla de construcción de `dim_airport`.

## 2.3 Diagnósticos de fechas y UTC

La nueva exploración detecta, en vuelos operados, 22,278,592 diferencias de salida y 22,299,868 diferencias de llegada clasificadas como horarios sospechosamente anticipados (desfase ≤ −720 minutos), además de 3,048,113 discrepancias entre desfase de llegada UTC y `arr_delay_minutes`. El notebook prueba sumar 24 horas a estas diferencias: clasifica 22,172,646 casos como compatibles con ese ajuste y deja 127,228 para revisión. También hay una diferencia de seis casos entre los totales de sospecha de dos celdas del notebook.

Estos valores son diagnósticos de conversión de hora local/UTC y cruce de medianoche, no evidencia de que el retraso de BTS esté mal medido. Antes de corregir los datos, el equipo debe revisar la lógica que compara timestamps y minutos, explicar los casos restantes y documentar qué campos se usarán para cada objetivo. En la carga piloto de enero de 2013 se reportaron 56 horarios programados UTC incompletos y 1,190 vuelos operados sin horario real UTC, aunque no hubo duraciones negativas ni inconsistencias de duración real.

## 3. Diccionario y convenciones

El diccionario existente contiene definiciones para variables de periodo, aerolínea, aeropuertos, retrasos, estado del vuelo, distancias, causas y retorno a puerta. Convenciones destacadas:

- `DayOfWeek`: 1=lunes hasta 7=domingo.
- `CancellationCode`: A=aerolínea, B=meteorología, C=sistema aéreo nacional, D=seguridad.
- Indicadores: 1=sí, 0=no, vacío=sin dato/no aplicable.
- Horarios `HHMM` locales; BTS representa medianoche como `2400` en algunos campos.
- Retrasos de salida y llegada en minutos; `DepDelayMinutes` y `ArrDelayMinutes` fijan adelantos en cero; `ArrDelay` conserva valores negativos.
- Distancia en millas.

El diccionario debe actualizarse para reflejar solo columnas del conjunto final y agregar variables derivadas, claves del modelo dimensional, reglas de nulos y la fecha/versión de extracción.

## 4. Hallazgos de calidad

| Hallazgo | Evidencia del notebook | Interpretación/decisión anotada |
|---|---|---|
| Nulos por estado | Campos de llegada vacíos para cancelados/desviados; causas vacías cuando no hay retraso ≥15 min; código solo en cancelaciones. | Nulos estructurales; no sustituir automáticamente por cero. |
| Vuelos normales incompletos | 5 sin registro de llegada; 350 de 9E en mayo de 2018 con hora/campos inconsistentes. | No imputar; enviar a cuarentena. |
| Causas incompletas en retrasados | 4 vuelos retrasados ≥15 min con alguna causa nula. | No repartir ni imputar minutos. |
| Estados contradictorios | 13 registros con `Cancelled = 1` y `Diverted = 1`, asociados a 2017, VX y F9. | Cuarentena. |
| Duplicados de clave | 4 filas duplicadas según fecha + aerolínea + número + origen + destino + hora CRS; una versión puede tener más datos operativos. | Conservar la mejor operación según regla ETL y registrar la otra. |
| Duplicados exactos | Otro notebook informa 21 copias exactas en 13 archivos. | La definición difiere del duplicado por clave; requiere explicitar criterio y conciliar. |
| Horas | No convertibles reportados: 0; aparece `2400`. | Convertir a `00:00`; validar cambio de día y zona horaria por separado. |
| Fechas y flags | `Year`, `Month`, `DayOfWeek`, `FlightDate` y los indicadores de 15 minutos se reportan coherentes. | Checks documentados en notebook. |
| Outliers | Retrasos extremos plausibles; taxi-in/out muy altos potencialmente anómalos. | Conservar outliers plausibles; revisar valores imposibles y marcar taxi extremos. |
| Categorías | El notebook declara pendiente revisar aerolíneas, códigos, estados, aeropuertos y ciudades. | Terminar auditoría contra catálogos antes de cerrar calidad. |
| Cobertura temporal | Octubre 2020 ausente. | Informar como limitación; evaluar impacto en análisis anual. |

## 5. Indicadores exploratorios disponibles

El notebook `Analisis_Datos_Parquets.ipynb` presenta tasas anuales de llegada retrasada y otros indicadores. La definición de retraso usada es llegada con al menos 15 minutos de demora. Tasas K1 reportadas:

| Año | K1 retraso llegada (%) | K2 puntualidad (%) | Duración media de retraso (min) | K4 cancelación (%) | Cobertura válida (%) |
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

**Reserva:** estas cifras se calcularon con una versión de Parquet y eliminación de duplicados exactos por archivo. Confirmar coincidencia con el conjunto `clean` y fórmulas oficiales antes de usarlas como baseline final. 2020 además carece de octubre.

## 6. Riesgos y limitaciones de datos

- Representatividad incompleta del año 2020.
- Cambios operativos y de volumen entre años pueden confundir comparaciones temporales.
- Causas reportadas solo en subconjuntos; `WeatherDelay` es minutos atribuidos a clima, no una observación meteorológica externa.
- Los grupos pequeños pueden producir rankings inestables; el documento de negocio establece un mínimo de 100 vuelos válidos.
- Las comparaciones de aerolíneas deben ajustar por ruta y periodo, y explicar tamaño/ponderación.

## 7. Pendientes auditables

- [ ] Conciliar filas por año/mes entre origen, carga raw, análisis y ETL.
- [ ] Confirmar la cifra oficial de archivos mensuales y filas.
- [ ] Resolver la diferencia de criterios entre duplicado exacto y duplicado por clave.
- [ ] Completar perfiles de categorías con catálogos BTS.
- [ ] Publicar diccionario actualizado para el dataset limpio y las dimensiones.
- [ ] Documentar representatividad de octubre de 2020 ausente en cada comparación.
- [ ] Registrar formalmente `dw_ready` (67,837,175) como versión analítica y reconciliarlo con el artefacto ETL anterior (67,837,176 clean).
- [ ] Obtener coordenadas para los 396 aeropuertos o documentar faltantes y cobertura tras el cruce.
- [ ] Revisar y aprobar la lógica local/UTC y las 127,228 diferencias aún no clasificadas como compatibles.

## Nota de referencia

Las cifras de `dw_ready`, esquema uniforme de 58 campos, cobertura mensual, estados, Lookup y diagnósticos UTC de esta actualización se extrajeron de los **outputs guardados** en `3-Data Preparation/Untitled0.ipynb` (celdas 8–27 y 29–55). El notebook declara como insumo el archivo `3-Data Preparation/dw_ready_parquet.rar`. Son resultados de ejecución del equipo revisados documentalmente; no se volvió a extraer ni procesar el archivo de 2.5 GB en esta revisión. Citar en el informe como **[D1]**.


## Revisión general — 11 de diciembre de 2026

La actualización del EDA precisa los nulos operativos: hay **972 registros** con faltantes de retraso no explicados por cancelación o desvío; **967** corresponden a 9E en mayo de 2018 y cinco a otros casos. En esos 967 registros, 634 carecen de retraso de salida y 350 de llegada (17 filas tienen ambos). Los horarios programados, distancia y duración programada sí están presentes. Se mantienen sin imputación ni eliminación hasta aclarar el origen. Además, se confirman 186 nulos de `CRSElapsedTime`: 173 vuelos cancelados y 13 desviados; ninguno en vuelos válidos.

En análisis predictivo, la tasa positiva del conjunto de prueba 2023 fue 21.21% para retraso entre vuelos elegibles y 1.329% para cancelaciones. La muestra test contiene 196,847 casos elegibles para retraso (41,745 positivos) y 200,000 para cancelación (2,658 positivos); es una muestra, no censo. [D2]

**Referencia añadida:** [D3] `Data Sets/Analisis_Datos_Parquets.ipynb`, celdas 14–20, y [D2] celdas 11, 16–17. Las cifras históricas estructurales [D1] no cambian.
