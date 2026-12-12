# Fase 5 — Evaluation

**Proyecto:** BTS On-Time Performance, 2013–2023  
**Estado de la evaluación:** el ETL actual quedó conciliado y el experimento O4/O5 se reejecutó sobre su capa `dw_ready`. Los indicadores descriptivos y rankings históricos siguen sujetos a revisión de sus filtros y agregaciones. No se localizó evidencia de pruebas de usabilidad ni de un dashboard publicado.
**Fuentes examinadas:** `2-Data Understanding/proyectoAnalisis.ipynb`; `2-Data Understanding/ALEXIS_Analisis_Datos_Parquets.ipynb`; `3-Data Preparation/02_etl.ipynb`; `3-Data Preparation/03_modelos_predictivos.ipynb` (RUN_ID `20261212T071301_582584Z`); `3-Data Preparation/04_Validacion_y_Carga_Piloto.ipynb`; Parquet `dw_ready` actualizados.

## 1. Propósito de la evaluación

Determinar si los resultados analíticos satisfacen objetivos y criterios de negocio, verificar desempeño en datos reservados, revisar errores por segmento, reproducibilidad y limitaciones, y recomendar continuar a piloto, iterar o cerrar.

## 2. Evidencia exploratoria disponible

Los indicadores anuales, patrones agregados y comparación entre aerolíneas de esta sección proceden de análisis exploratorios previos sobre los Parquet fuente. No se han recalculado a partir de `clean`; se presentan como evidencia exploratoria y requieren validación de denominadores, filtros y cobertura. En cambio, la evaluación predictiva que se describe más adelante sí corresponde al `dw_ready` actual.

### 2.1 Indicadores anuales

El notebook presenta los siguientes K1–K5/K7. Se deben reconciliar con el dataset limpio y con las medidas oficiales antes de la publicación.

| Año | Tasa retraso K1 (%) | Puntualidad K2 (%) | Media retraso entre vuelos retrasados K3 (min) | Cancelación K4 (%) | Cobertura válida K7 (%) |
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

2020 tiene once meses disponibles, de modo que su tasa no representa un año completo. La tasa de retraso más alta de esta tabla es 21.85% en 2014; la menor es 9.94% en 2020. La duración media de demora entre vuelos retrasados sube de 56.68 minutos en 2013 a 69.01 en 2023.

### 2.2 Estacionalidad agregada

- Meses con tasas más altas en la narrativa del notebook: junio 23.49%, julio 22.67%, diciembre 21.09%.
- Tasas más bajas: septiembre 14.82%, noviembre 15.05%, octubre 15.85%.
- Días con tasas más altas: viernes 20.53%, jueves 20.36%; más bajas: sábado 16.95%, martes 17.31%.
- Horas programadas con tasas alrededor de 26%: 18:00–20:00; a las 05:00: 7.94%.

Son agregados del periodo 2013–2023. Para responder si se repiten de manera consistente, debe analizarse la variación interanual y el efecto de la ausencia de octubre de 2020.

### 2.3 Aerolíneas en rutas/años compartidos

El notebook forma grupos por año, origen, destino y aerolínea, y compara la tasa de la aerolínea con el promedio de tasas de las compañías que comparten ese grupo. Reporta 56,546 grupos compartidos y las diferencias medias siguientes:

| Aerolínea | Grupos ruta-año comparados | Diferencia media vs. promedio del grupo (puntos porcentuales) |
|---|---:|---:|
| DL | 6,215 | −3.30 |
| YX | 2,863 | −2.53 |
| VX | 385 | −2.44 |
| B6 | 2,493 | +4.32 |
| F9 | 2,993 | +3.81 |
| G4 | 285 | +3.51 |

El cálculo es preliminar. El Business Understanding exige un mínimo de 100 vuelos válidos por grupo; se debe confirmar que el umbral se aplique, explicar ponderación/promedio y consolidar correctamente duplicados de grupos antes de cerrar el ranking.

## 3. Resultado O1: no aprobado para publicación

El análisis exploratorio de aeropuertos devuelve tasas de 93–96% para los primeros destinos, con conteos de 29–48 mil vuelos por aeropuerto. Estas tasas no son compatibles con las tasas generales de 9.94–21.85% y el volumen parece no representar la cobertura de once años. Por esta inconsistencia, O1 no se considera aprobado para publicación y sus cifras no se reportan como hallazgo final.

**Acción de evaluación:** recomputar sobre el dataset `clean`, verificar numerador (vuelos con `ArrDelayMinutes >= 15`) y denominador (todos los vuelos válidos con `Cancelled=0`, `Diverted=0` y retraso informado), confirmar agrupación/concatenación por aeropuerto, aplicar umbral de muestra y reconciliar contra SQL.

## 4. Modelos y evaluación de negocio

El notebook actual [D9] compara una baseline y tres clasificadores por objetivo, con validación 2022, test 2023 y matrices de confusión. La selección de modelo y umbral se realizó con validación; los resultados de test no se utilizaron para reajustar el experimento. La comparación completa aparece en la sección correspondiente.

Tampoco se localizaron registros de validación del dashboard con stakeholders, conciliación SQL vs. dashboard ni evidencia del cumplimiento de las metas del Business Understanding.

### 4.1 Validación del lote piloto en PostgreSQL

El notebook nuevo documenta una carga piloto del mes de enero de 2013. Se compararon los **509,519 registros esperados** contra los **509,519 cargados**. El lote se clasificó en 500,827 vuelos válidos, 7,561 cancelados y 1,131 desviados; 88,210 vuelos válidos registraron retraso de llegada de al menos 15 minutos, equivalente a **17.61%** del denominador válido del piloto.

En la auditoría reportada: 100% de las claves de fecha, aerolínea y aeropuertos se resolvieron; no se detectaron duplicados de negocio; faltantes de número de vuelo, hora programada, origen igual a destino o granularidad inválida fueron cero; tampoco se marcaron inconsistencias en los flags de retraso, distancias no válidas o duraciones negativas para este lote. El notebook registra 44.89 segundos de carga (11,350 registros/segundo). Para este lote informa unos 173 MB de datos y 11 MB de índices; extrapola 23.87 GiB para el histórico. Esa cifra es una proyección lineal, no el tamaño observado de una carga histórica completa.

Este resultado valida el lote de enero de 2013 como control del modelo dimensional. La carga de ese piloto no acredita la carga integral de la versión actual; la tasa de 17.61% no debe usarse como resultado general.

El piloto sí mantiene observaciones pendientes sobre UTC: 56 horarios programados incompletos y 1,190 vuelos operados sin hora UTC real. Los indicadores de retraso y duración no mostraron anomalías bajo las reglas ejecutadas, pero el diagnóstico de desfases y cruces de medianoche requiere completarse según lo descrito en Data Understanding.

## 5. Decisión de fase

**Conclusión de la evaluación:** la preparación ETL y la evaluación predictiva actual cuentan con evidencia reproducible. Sin embargo, no se puede afirmar cumplimiento integral ni preparación para producción: O1 sigue sin validarse, faltan umbrales de aceptación acordados para los modelos y no se localizaron dashboard publicado ni pruebas de usabilidad. Los resultados exploratorios agregados requieren una comprobación final contra las consultas SQL y las reglas de negocio.

## 6. Limitaciones y acciones recomendadas

- **Por completar:** Reconciliar métricas anuales con los Parquet clean y el SQL dimensional.
- **Por completar:** Recalcular O1 y verificar denominador, ordenamiento y cobertura.
- **Por completar:** Aplicar mínimo de 100 vuelos por grupo en O1/O3 y reportar cobertura excluida.
- **Por completar:** Desglosar O2 por año para probar estabilidad temporal.
- **Completado:** Ejecutar O4 (retraso ≥15 min) y O5 (cancelación) con partición temporal y baseline.
- **Completado:** Se incorporaron matrices de confusión y métricas para ambos objetivos.
- **Por completar:** Acordar umbrales de aceptación y costos relativos de error.
- **Por completar:** Conciliar KPIs del dashboard con SQL y documentar validación con usuarios.
- **Por completar:** Registrar errores y decisión de despliegue; los resultados actuales no respaldan el uso operativo del clasificador de cancelaciones.

## Nota de referencia

La conciliación del ETL está documentada en `3-Data Preparation/02_etl.ipynb` [D7]. La evaluación predictiva actual está documentada en `3-Data Preparation/03_modelos_predictivos.ipynb`, RUN_ID `20261212T071301_582584Z` [D9]. La evidencia de la carga piloto de enero de 2013 corresponde a `3-Data Preparation/04_Validacion_y_Carga_Piloto.ipynb`; no representa una carga histórica completa del `dw_ready` actual.


## Resultados predictivos actuales — 12 de diciembre de 2026

La evaluación predictiva actual está disponible en [D9]. En el test 2023, el Random Forest seleccionado para retraso alcanzó **precision 0.2735, recall 0.6642, F1 0.3875, ROC-AUC 0.6425 y average precision 0.3063**, con 26,846 verdaderos positivos, 71,306 falsos positivos y 13,573 falsos negativos (n=196,895). La baseline de clase mayoritaria obtuvo accuracy 0.7947, pero F1=0 y recall=0; por tanto, accuracy aislada sería engañosa.

Para cancelaciones, la regresión logística elegida alcanzó **precision 0.0247, recall 0.1835, F1 0.0435, ROC-AUC 0.6259 y average precision 0.0202**, con 479 verdaderos positivos, 18,926 falsos positivos y 2,131 falsos negativos (n=200,000). La baseline tuvo accuracy 0.9870, pero no identificó cancelaciones. La mejora de ranking sobre baseline es pequeña y la precisión de alertas es baja; este resultado **no justifica uso operativo** sin rediseño y análisis de costos/beneficios.

El resultado de retrasos muestra capacidad discriminativa modesta: detecta cerca de 66% de los positivos, a costa de muchas alertas falsas. El proyecto no debe declarar impacto operativo probado, dado que no hay piloto con usuarios ni intervención evaluada. Los resultados son de muestras de test, y la notebook advierte que no certifica ausencia de duplicados en el universo completo.

La carga piloto de enero de 2013 valida un lote, no el histórico completo. El cargador actual automatiza la ingesta de `dw_ready`, pero todavía se debe documentar una ejecución completa con el conteo vigente. La ausencia de dashboard y pruebas de usabilidad impide cerrar la evaluación del producto analítico.


## Curvas precisión–recall del test 2023

Las curvas ayudan a interpretar el efecto del desbalance de clases: para cancelaciones, la precisión apenas supera la prevalencia base, mientras que para retrasos hay una mejora modesta.

![Curvas precisión–recall para retraso de llegada en la prueba 2023](figuras/modelo_test_2023_1.png)

*Figura: comparación de los cuatro candidatos para O4. La prevalencia de la clase positiva sirve como referencia; Random Forest logra AP aproximada de 0.30.*

![Curvas precisión–recall para cancelaciones en la prueba 2023](figuras/modelo_test_2023_2.png)

*Figura: comparación de los cuatro candidatos para O5. La precisión permanece baja y cercana a la prevalencia de cancelaciones; el resultado no respalda uso operativo.*


## Comparación completa de candidatos en test 2023

Las tablas presentan resultados de todos los clasificadores evaluados. AP significa average precision. El umbral de cada candidato fue fijado en validación 2022; no se reajustó usando test.

### Retraso de llegada (O4)

| Modelo | Accuracy | Precision | Recall | F1 | ROC-AUC | AP |
|---|---:|---:|---:|---:|---:|---:|
| Baseline | 0.7947 | 0.0000 | 0.0000 | 0.0000 | 0.5000 | 0.2053 |
| Regresión logística | 0.5710 | 0.2717 | 0.6484 | 0.3829 | 0.6310 | 0.2880 |
| Árbol de decisión | 0.5314 | 0.2609 | 0.6997 | 0.3801 | 0.6307 | **0.2945** |
| Random Forest (seleccionado) | 0.5689 | 0.2735 | 0.6642 | **0.3875** | **0.6425** | 0.3063 |

El mayor F1 corresponde a Random Forest (0.3875), con ventaja pequeña sobre regresión logística (0.3829). El árbol maximiza recall, útil si se desea reducir falsos negativos, pero con menor precisión. Elegir el umbral depende del costo de pasar por alto un retraso frente al costo de emitir una alerta equivocada.

Matriz de confusión de Random Forest (real × predicho):

| | Predicho no retraso | Predicho retraso |
|---|---:|---:|
| Real no retraso | 85,170 (TN) | 71,306 (FP) |
| Real retraso | 13,573 (FN) | 26,846 (TP) |

### Cancelaciones (O5)

| Modelo | Accuracy | Precision | Recall | F1 | ROC-AUC | AP |
|---|---:|---:|---:|---:|---:|---:|
| Baseline | **0.9870** | 0.0000 | 0.0000 | 0.0000 | 0.5000 | 0.0133 |
| Regresión logística (seleccionado) | 0.8947 | **0.0247** | 0.1835 | **0.0435** | **0.6259** | **0.0202** |
| Árbol de decisión | 0.5871 | 0.0181 | **0.5751** | 0.0351 | 0.5795 | 0.0160 |
| Random Forest | 0.7988 | 0.0194 | 0.2916 | 0.0364 | 0.6032 | 0.0183 |

La regresión logística lidera F1, ROC-AUC y AP, pero su precision es solo 2.5%. El árbol recupera más cancelaciones (recall 57.5%) pero genera 81,478 falsas alarmas y su precision es 1.81%. Ninguna alternativa actual ofrece un equilibrio operativo convincente.

Matriz de confusión de regresión logística (real × predicho):

| | Predicho no cancelado | Predicho cancelado |
|---|---:|---:|
| Real no cancelado | 178,464 (TN) | 18,926 (FP) |
| Real cancelado | 2,131 (FN) | 479 (TP) |

Las curvas precisión–recall insertadas arriba complementan las tablas: la línea de prevalencia muestra el rendimiento esperado de una clasificación sin capacidad de ranking. Para O4, la mejora sobre prevalencia existe, aunque es modesta; para O5, las curvas permanecen cerca de la prevalencia de 1.305%.

## Actualización final de evaluación con [D10] — 12 de diciembre de 2026

El análisis final de Parquets añade una lectura consolidada de resultados de negocio y una nueva ejecución exploratoria para O5. Los siguientes resultados pasan a ser la referencia descriptiva más reciente del informe, con las reservas de cobertura y consistencia que se detallan abajo.

### Hallazgos descriptivos confirmados como resultados exploratorios

- El `ArrDelay` de los vuelos válidos tiene media de 4.70 minutos, mediana −6, percentil 90 de 36 y percentil 99 de 180. El 62.48% llegó antes del horario programado; 18.83% presentó una demora de al menos 15 minutos.
- La tasa de demora ≥15 minutos es más alta en junio (23.49%), julio (22.67%) y diciembre (21.09%); los valores menores son septiembre (14.82%), noviembre (15.05%) y octubre (15.85%). Por día, viernes registra 20.53% y jueves 20.36%, frente a 16.95% el sábado. Las horas 18:00–20:00 rondan 26%; las 05:00 registran 7.94%.
- La correlación entre retraso de salida y llegada es fuerte (Pearson 0.9571); distancia y duración programada también se asocian estrechamente (0.9833). En la muestra correlacional de 1.31 millones de vuelos, distancia y retrasos tienen correlaciones cercanas a cero. Estas relaciones no implican causalidad.
- La puntualidad global es 81.17% sobre vuelos operados y 79.35% al incluir cancelaciones/desvíos en la base total, una brecha de 1.82 puntos porcentuales. En 2020, con once meses disponibles, estas cifras son 90.06% y 84.12%, y la brecha es 5.94 puntos; la tasa de cancelación anual fue 6.44%.
- En la distribución anual de minutos atribuidos a causas, LateAircraftDelay concentra la mayor participación durante la mayoría de los años (aprox. 39–42%). CarrierDelay lidera en 2020–2023 (41.56% en 2020 y 36.43% en 2023). En 2023 la participación fue 40.03% LateAircraft, 36.43% Carrier y 18.09% NAS. Estos porcentajes son descriptivos de causas reportadas, no estimaciones de impacto causal.

### O5: nueva evidencia y decisión

La salida ejecutada de [D10] presenta, con umbral 0.16, ROC-AUC 0.5839, PR-AUC 0.0254, precision 0.0255, recall 0.5753 y F1 0.0489 sobre 3,394,255 casos de test (67,278 cancelaciones). El modelo recupera más cancelaciones que con umbral 0.50, pero la precision sigue siendo 2.55%; por cada 100 alertas, aproximadamente 97 no corresponden a una cancelación. La evaluación no acredita utilidad operativa. Como el markdown de la misma notebook reporta números diferentes a la salida ejecutada, estos resultados quedan sujetos a corrección y reproducción.

### Cifras que no se aprueban como resultados finales

- **O1, ranking de aeropuertos:** las tasas de 93–96% reportadas en la tabla no concuerdan con las tasas generales de 9.94–21.85%, y los denominadores de 32–48 mil vuelos parecen incompletos para once años. No usar esos puestos para asignar recursos; recomputar con universo, filtros y conteos conciliados.
- **O3, diferencias de aerolíneas:** DL (−3.30 pp), YX (−2.53 pp) y VX (−2.44 pp) aparecen por debajo de sus pares en grupos ruta-año; B6 (+4.32 pp), F9 (+3.81 pp) y G4 (+3.51 pp) por encima. Mantenerlo como señal exploratoria hasta aplicar/documentar el mínimo de 100 vuelos válidos, ponderación y tratamiento de grupos comparables.
- **Cobertura/duplicados:** no combinar mensuales y anuales en una misma lectura recursiva. [D10] reporta duplicados exactos, mientras el ETL mantiene una conciliación independiente y auditada; el informe no equipara los conteos sin correspondencia de registros.

En consecuencia, la decisión de fase se mantiene: ETL y exploración están documentados y el nuevo notebook enriquece la evaluación, pero O1 no está aprobado, O3 es exploratorio, O5 no es apto para operación y faltan validación SQL, pruebas con usuarios y publicación del dashboard. [D10]

**[D10]** Equipo del proyecto. (2026, 12 de diciembre). *02_Analisis_Datos_Parquets.ipynb* [Cuaderno Jupyter de resultados exploratorios y evaluación actualizada de cancelaciones]. Proyecto Integrador de Análisis de Datos.
