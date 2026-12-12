# Fase 2 — Data Understanding

**Proyecto:** BTS On-Time Performance, 2013–2023  
**Estado (12-dic-2026):** se generaron Parquet mensuales de 35 campos y hay evidencia local de un reprocesamiento ETL reciente, pero las capas `clean`, `cuarentena` y `dw_ready` no están completas ni conciliadas entre sí. Los resultados EDA y predictivos previos siguen siendo evidencia de versiones anteriores y no deben atribuirse automáticamente a la nueva salida.
**Fuentes revisadas:** `2-Data Understanding/01_Transformacion_CSV_Parquet.ipynb`; `2-Data Understanding/parquet_anio/`; `3-Data Preparation/02_etl.ipynb`; salidas Parquet locales; `3-Data Preparation/Untitled0.ipynb`; `3-Data Preparation/10_modelos_predictivos_BTS_prediccion.ipynb`; diccionario y enunciado.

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

La versión más reciente de `02_etl.ipynb` define reglas de fecha y calendario, campos esenciales, origen/destino, distancia, cancelación y código, estados contradictorios, duraciones y consistencia de indicadores de 15 minutos. También identifica duplicados exactos sobre las 35 columnas fuente, sin `archivo_origen`, y deriva zonas horarias, festivos y horarios programados UTC. Sus celdas no tienen outputs guardados. La auditoría directa de los archivos locales encontró lo siguiente:

| Capa local | Archivos anuales | Filas leídas | Observación |
|---|---:|---:|---|
| Raw mensual | 131 | 67,837,552 | Cobertura completa de los archivos presentes. |
| `clean` | 10 | 61,108,386 | Años 2013–2021 y 2023; no aparece 2022. |
| `cuarentena` | 10 | 41 | Mismos años que `clean`; no aparece 2022. |
| `dw_ready` | 11 | 67,837,518 | Incluye 2022, pero `clean` no; no concilia con raw ni con `clean`. |

Las carpetas `clean` y `cuarentena` actuales no permiten verificar `raw = clean + cuarentena`, pues falta la partición 2022. La carpeta `dw_ready` contiene una partición 2022 y totales por año distintos a los outputs de la versión previa (67,837,175); su mezcla de versiones impide considerarla una liberación reconciliada. No se atribuye causa a la partición faltante sin un log de ejecución.

Reglas de lectura que se mantienen:

- Los nulos de causas, código de cancelación y campos de llegada pueden ser estructurales; no deben convertirse automáticamente en cero.
- `2400` se interpreta como `00:00`; el cambio de fecha requiere una regla explícita.
- Los valores extremos de retraso no se eliminan solo por superar un umbral estadístico.
- La deduplicación nueva es exacta sobre las 35 columnas disponibles. No identifica duplicados operativos que difieran en algún campo; además, la ausencia del número de vuelo impide formar una clave operativa fiable.
- Falta octubre de 2020; cualquier comparación anual que use 2020 debe declararlo como año de once meses.

## 4. Hallazgos exploratorios previos

Los indicadores y visualizaciones que ya figuran en este documento y en el informe proceden de notebooks de análisis anteriores. Entre ellos se encuentran las tasas anuales K1, las tendencias por mes, día y hora, la comparación de aerolíneas por ruta-año y las curvas de evaluación predictiva. Son evidencia exploratoria reproducible de las versiones que indican sus notebooks, pero **no han sido recalculadas sobre las capas locales recién generadas**.

La serie anual reportada previamente situó K1 entre 9.94% (2020, once meses) y 21.85% (2014); para 2022 fue 21.08% y para 2023 20.56%. Las cifras deben volver a calcularse sobre un `clean` completo antes de presentarlas como resultados finales. El ranking aeroportuario sigue descartado: produjo tasas de 93–96% incompatibles con los agregados generales.

## 5. Diccionario y variables disponibles

El diccionario actual describe campos BTS; debe indicar explícitamente qué columnas quedan en la selección de 35, las derivaciones añadidas por ETL y los atributos ausentes. La nueva capa no trae mediciones meteorológicas externas: `WeatherDelay` representa minutos de retraso atribuidos a meteorología. Tampoco incorpora coordenadas aeroportuarias.

La versión antigua de `dw_ready` reportaba 58 columnas, zonas horarias, tiempos reales, campos derivados y 21 aerolíneas/396 aeropuertos con correspondencia en Lookup, aunque sin coordenadas. Esos atributos pertenecen a otra generación del dataset y no deben describirse como disponibles en la nueva salida sin verificar el esquema físico actual.

## 6. Riesgos y decisiones pendientes

- Completar y volver a generar los 11 años de `clean`, `cuarentena` y `dw_ready` con una única ejecución identificable.
- Conciliar por año y mes los 67,837,552 registros raw, las reglas de exclusión y todos los conteos finales.
- Corregir la auditoría recursiva que suma Parquet mensuales y consolidados anuales a la vez.
- Versionar el esquema de 35 campos frente al `dw_ready` anterior de 58 campos y definir cuál alimentará PostgreSQL, EDA y modelos.
- Revisar las reglas de UTC/medianoche y verificar coordenadas si sigue requerido el mapa.
- Recalcular K1–K8, O1–O3 y gráficos sobre el dataset reconciliado; probar estabilidad por año.
- Aplicar el mínimo de 100 vuelos válidos por grupo en rankings oficiales y documentar ponderación en O3.

## Referencias de evidencia

- **[D6]** `2-Data Understanding/01_Transformacion_CSV_Parquet.ipynb`, selección de columnas, transformación mensual/anual y outputs de inventario/EDA. El conteo duplicado de 135,675,104 proviene de recorrer ambos niveles de archivos.
- **[D7]** `3-Data Preparation/02_etl.ipynb`, código del nuevo flujo. Las reglas están escritas, pero el notebook no conserva outputs de ejecución.
- **[D8]** Auditoría de solo lectura de los Parquet existentes en `parquet_anio/`, `clean/`, `cuarentena/` y `dw_ready/`, realizada el 12-dic-2026. Refleja el estado de archivos locales en esa fecha y detecta capas incompletas/no conciliadas.
- **[D1]** `3-Data Preparation/Untitled0.ipynb`, outputs de una generación anterior de `dw_ready` (67,837,175 filas, 58 columnas, 11 particiones); evidencia histórica que no describe automáticamente las capas recién regeneradas.
