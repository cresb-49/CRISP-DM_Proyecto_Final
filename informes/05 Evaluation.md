# Fase 5 — Evaluation

**Proyecto:** BTS On-Time Performance, 2013–2023  
**Estado (revisión 12-dic-2026):** los resultados EDA y modelos O4/O5 existen para versiones anteriores del conjunto. No se han recalculado sobre el nuevo ETL, cuyas capas locales están incompletas y no conciliadas. No se encontró evidencia de pruebas de usabilidad ni dashboard publicado.
**Fuentes examinadas:** `2-Data Understanding/proyectoAnalisis.ipynb`; `2-Data Understanding/ALEXIS_Analisis_Datos_Parquets.ipynb`; `3-Data Preparation/Untitled0.ipynb`; `3-Data Preparation/10_modelos_predictivos_BTS_prediccion.ipynb`; nuevos Parquet locales revisados el 12-dic-2026.

## 1. Propósito de la evaluación

Determinar si los resultados analíticos satisfacen objetivos y criterios de negocio, verificar desempeño en datos reservados, revisar errores por segmento, reproducibilidad y limitaciones, y recomendar continuar a piloto, iterar o cerrar.

## 2. Evidencia exploratoria disponible

Los valores, curvas y gráficos descritos en esta sección son de notebooks y versiones anteriores de los Parquet. Se conservan como evidencia de aquellas ejecuciones, pero no han sido recalculados sobre las salidas locales del ETL nuevo (35 campos), que aún no concilian. No se deben presentar como evaluación de la versión vigente de `clean`/`dw_ready`.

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

El notebook de aeropuertos devuelve tasas de 93–96% para los primeros destinos, con conteos de 29–48 mil vuelos por aeropuerto. Estas tasas no son compatibles con las tasas generales de 9.94–21.85% y el volumen parece no representar la cobertura de once años. No se reportan como hallazgo final.

**Acción de evaluación:** recomputar sobre el dataset `clean`, verificar numerador (vuelos con `ArrDelayMinutes >= 15`) y denominador (todos los vuelos válidos con `Cancelled=0`, `Diverted=0` y retraso informado), confirmar agrupación/concatenación por aeropuerto, aplicar umbral de muestra y reconciliar contra SQL.

## 4. Modelos y evaluación de negocio

La evidencia inicial no incluía modelos; el notebook nuevo [D2] añade cuatro candidatos, baseline, validación 2022, test 2023 y matrices de confusión. La comparación completa de candidatos, las matrices de confusión y su interpretación aparecen en la sección “Comparación completa de candidatos en test 2023”.

Tampoco se localizaron registros de validación del dashboard con stakeholders, conciliación SQL vs. dashboard ni evidencia del cumplimiento de las metas del Business Understanding.

### 4.1 Validación del lote piloto en PostgreSQL

El notebook nuevo documenta una carga piloto del mes de enero de 2013. Se compararon los **509,519 registros esperados** contra los **509,519 cargados**. El lote se clasificó en 500,827 vuelos válidos, 7,561 cancelados y 1,131 desviados; 88,210 vuelos válidos registraron retraso de llegada de al menos 15 minutos, equivalente a **17.61%** del denominador válido del piloto.

En la auditoría reportada: 100% de las claves de fecha, aerolínea y aeropuertos se resolvieron; no se detectaron duplicados de negocio; faltantes de número de vuelo, hora programada, origen igual a destino o granularidad inválida fueron cero; tampoco se marcaron inconsistencias en los flags de retraso, distancias no válidas o duraciones negativas para este lote. El notebook registra 44.89 segundos de carga (11,350 registros/segundo). Para este lote informa unos 173 MB de datos y 11 MB de índices; extrapola 23.87 GiB para el histórico. Esa cifra es una proyección lineal, no el tamaño observado de una carga histórica completa.

Este resultado valida el lote de enero de 2013 como control histórico del pipeline. La evidencia añadida en [D4] documenta después la carga de los 131 meses disponibles; la tasa piloto de 17.61% no debe usarse como resultado general.

El piloto sí mantiene observaciones pendientes sobre UTC: 56 horarios programados incompletos y 1,190 vuelos operados sin hora UTC real. Los indicadores de retraso y duración no mostraron anomalías bajo las reglas ejecutadas, pero el diagnóstico de desfases y cruces de medianoche requiere completarse según lo descrito en Data Understanding.

## 5. Decisión de fase

**Estado de la revisión inicial:** evaluación parcial. La revisión del 11 de diciembre incorpora resultados predictivos y carga histórica; todavía no permite declarar cumplimiento integral ni preparación para producción. Permanecen pendientes dashboard, pruebas de usuario, validación de rankings y definición consistente de objetivos.

## 6. Pendientes auditables

- [ ] Reconciliar métricas anuales con los Parquet clean y el SQL dimensional.
- [ ] Recalcular O1 y verificar denominador, ordenamiento y cobertura.
- [ ] Aplicar mínimo de 100 vuelos por grupo en O1/O3 y reportar cobertura excluida.
- [ ] Desglosar O2 por año para probar estabilidad temporal.
- [x] Ejecutar O4 (retraso ≥15 min) y O5 (cancelación) con partición temporal y baseline.
- [x] Incorporar matrices de confusión y métricas; [ ] acordar umbrales de aceptación y costos de error.
- [ ] Conciliar KPIs del dashboard con SQL y documentar validación con usuarios.
- [ ] Registrar errores y decisión de despliegue; los resultados actuales no respaldan el uso operativo del clasificador de cancelaciones.

## Nota de referencia

Las cifras de auditoría y carga piloto de enero de 2013 provienen de outputs guardados en `3-Data Preparation/Untitled0.ipynb`, celdas 93–95. El notebook reporta igualdad entre filas esperadas y cargadas, y una carga en PostgreSQL; no representa la carga completa de los once años. Citar esta evidencia como **[D1]**.


## Revisión general — 11 de diciembre de 2026

La evaluación predictiva temporal está disponible en [D2]. En el test 2023, el Random Forest seleccionado para retraso alcanzó **precision 0.2785, recall 0.6573, F1 0.3912, ROC-AUC 0.6361 y average precision 0.2979**, con 27,437 verdaderos positivos, 71,076 falsos positivos y 14,308 falsos negativos (n=196,847). La baseline de clase mayoritaria obtuvo accuracy 0.7879, pero F1=0 y recall=0; por tanto, accuracy aislada sería engañosa.

Para cancelaciones, la regresión logística elegida alcanzó **precision 0.0260, recall 0.1313, F1 0.0434, ROC-AUC 0.6181 y average precision 0.0202**, con 349 verdaderos positivos, 13,089 falsos positivos y 2,309 falsos negativos (n=200,000). La baseline tuvo accuracy 0.9867, pero no identificó cancelaciones. La mejora de ranking sobre baseline es pequeña y la precisión de alertas es baja; este resultado **no justifica uso operativo** sin rediseño, calibración y análisis de costos/beneficios.

El resultado de retrasos muestra capacidad discriminativa modesta: detecta cerca de 66% de los positivos, a costa de muchas alertas falsas. El proyecto no debe declarar impacto operativo probado, dado que no hay piloto con usuarios ni intervención evaluada. Los resultados son de muestras de test, y la notebook advierte que no certifica ausencia de duplicados en el universo completo.

La carga histórica de PostgreSQL está documentada para una versión anterior de `dw_ready` (131 meses y 67,837,175 filas) [D4]. No se ha validado contra las capas locales generadas por el ETL nuevo [D7, D8]; por ello, esa evidencia no cierra la evaluación de la versión actual ni confirma dashboard o pruebas de usabilidad.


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
| Baseline | 0.7879 | 0.0000 | 0.0000 | 0.0000 | 0.5000 | 0.2121 |
| Regresión logística | 0.5701 | 0.2785 | 0.6460 | 0.3892 | 0.6257 | 0.2915 |
| Árbol de decisión | 0.5373 | 0.2679 | 0.6818 | 0.3846 | 0.6262 | **0.2982** |
| Random Forest (seleccionado) | 0.5662 | 0.2785 | 0.6573 | **0.3912** | **0.6361** | 0.2979 |

El mayor F1 corresponde a Random Forest (0.3912), con ventaja pequeña sobre regresión logística (0.3892). El árbol maximiza recall, útil si se desea reducir falsos negativos, pero con menor precisión. Elegir el umbral depende del costo de pasar por alto un retraso frente al costo de emitir una alerta equivocada.

Matriz de confusión de Random Forest (real × predicho):

| | Predicho no retraso | Predicho retraso |
|---|---:|---:|
| Real no retraso | 84,026 (TN) | 71,076 (FP) |
| Real retraso | 14,308 (FN) | 27,437 (TP) |

### Cancelaciones (O5)

| Modelo | Accuracy | Precision | Recall | F1 | ROC-AUC | AP |
|---|---:|---:|---:|---:|---:|---:|
| Baseline | **0.9867** | 0.0000 | 0.0000 | 0.0000 | 0.5000 | 0.0133 |
| Regresión logística (seleccionado) | 0.9230 | **0.0260** | 0.1313 | **0.0434** | **0.6181** | **0.0202** |
| Árbol de decisión | 0.6206 | 0.0166 | **0.4722** | 0.0320 | 0.5743 | 0.0171 |
| Random Forest | 0.8679 | 0.0226 | 0.2118 | 0.0409 | 0.6017 | 0.0192 |

La regresión logística lidera F1, ROC-AUC y AP, pero su precision es solo 2.6%. El árbol recupera más cancelaciones (recall 47.2%) pero genera 74,485 falsas alarmas y su precision es 1.66%. Ninguna alternativa actual ofrece un equilibrio operativo convincente.

Matriz de confusión de regresión logística (real × predicho):

| | Predicho no cancelado | Predicho cancelado |
|---|---:|---:|
| Real no cancelado | 184,253 (TN) | 13,089 (FP) |
| Real cancelado | 2,309 (FN) | 349 (TP) |

Las curvas precisión–recall ya insertadas arriba complementan las tablas: la línea de prevalencia muestra el rendimiento esperado de una clasificación sin capacidad de ranking. Para O4, la mejora sobre prevalencia existe, aunque es modesta; para O5, las curvas permanecen muy cercanas a la prevalencia de 1.33%.
