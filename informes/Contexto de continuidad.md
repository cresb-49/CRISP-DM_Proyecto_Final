# Contexto de continuidad — Proyecto Final de Análisis de Datos

**Fecha de actualización:** 12 de diciembre de 2026  
**Proyecto:** análisis de puntualidad y operaciones aéreas de Estados Unidos con datos BTS, período 2013–2023.  
**Carpeta de trabajo:** `/Users/benjamin/Proyectos/Proyecto Final`.

## Objetivo del trabajo

Documentar el proyecto conforme a CRISP-DM y producir un informe final sustentado en las fuentes del equipo. Se crearon documentos Markdown por fase para mantener los hallazgos, decisiones y pendientes auditables. Todos los nuevos archivos y recursos de documentación se guardan dentro de `tmp/`; no crear ni modificar archivos en las carpetas de fuentes del proyecto.

## Instrucciones de continuidad

- Antes de agregar conclusiones, revisar los notebooks y documentos fuente vigentes.
- Tratar los outputs de notebooks como evidencia de una ejecución registrada; distinguirlos de requisitos, proyecciones y propuestas.
- No presentar una cifra exploratoria como resultado aprobado cuando las notas de los documentos advierten problemas de definición, duplicados o denominadores.
- Mantener las limitaciones visibles: falta octubre de 2020, discrepancia antigua de una fila, coordenadas de aeropuerto nulas, incertidumbre en diagnósticos UTC, ranking aeroportuario no validado y ausencia de evidencia de dashboard/usabilidad.
- Conservar imágenes y Markdown en `tmp/`. Las rutas de las imágenes en los MD son relativas a `tmp/figuras/`.
- Actualizar `Control de cambios.md` al modificar artefactos.
- No afirmar que los modelos están listos para producción: O5, en particular, tiene precisión muy baja.

## Artefactos Markdown vigentes

- `tmp/01 Business Understanding.md` — objetivos, canvas, KPIs, criterios y contradicciones del alcance.
- `tmp/02 Data Understanding.md` — inventario, diccionario, calidad, análisis y limitaciones de datos.
- `tmp/03 Data Preparation.md` — ETL, conteos, controles y carga en PostgreSQL.
- `tmp/04 Modeling.md` — esquema dimensional y modelos predictivos O4/O5.
- `tmp/05 Evaluation.md` — métricas, validaciones, comparación de modelos y pendientes.
- `tmp/06 Deployment.md` — estado de base de datos y entregables de despliegue pendientes.
- `tmp/Informe final.md` — narración integrada y figuras del análisis.
- `tmp/Control de cambios.md` — historial de actualizaciones (última versión registrada: 0.8).
- `tmp/Contexto de continuidad.md` — este documento.
- `tmp/figuras/` — 13 PNG usados en el informe final, más los archivos de gráficas originales derivados de notebooks; revisar nombres antes de reutilizar.

## Fuentes principales revisadas

- Enunciado: `Proyecto Final Analisis De Datos.docx.pdf`.
- Guía de informe: `Guia Informe Final.md`.
- Business Understanding: `1-Bussines Understandig/Bussines Understandig.docx`.
- Preparación y carga dimensional: `3-Data Preparation/Untitled0.ipynb`.
- Clasificación predictiva: `3-Data Preparation/10_modelos_predictivos_BTS_prediccion.ipynb`, ejecución `RUN_ID 20261211T073650_883646Z`.
- Exploración Parquet: `Data Sets/Analisis_Datos_Parquets.ipynb`.
- Dataset comprimido referido por el notebook: `3-Data Preparation/dw_ready_parquet.rar` (aprox. 2.69 GB; no se volvió a extraer en estas revisiones).

## Estado general del proyecto

El trabajo cubre vuelos BTS reportados entre 2013 y 2023. El conjunto preparado `dw_ready` tiene 67,837,175 registros en 11 Parquet anuales, con 58 columnas. Hay 131 de los 132 meses calendario esperados; falta octubre de 2020. La carga en PostgreSQL documenta 67,837,175 vuelos en los 131 meses disponibles (100% del inventario presente), no cobertura completa de todos los meses del calendario.

Estados observados en `dw_ready`: 66,312,441 vuelos válidos, 1,364,347 cancelados y 160,387 desviados. Lookup cubre 21 aerolíneas y 396 aeropuertos; faltan coordenadas de latitud/longitud para los 396 aeropuertos, por lo que el mapa requerido aún no está respaldado.

Una salida antigua de ETL reportó `clean = 67,837,176` y cuarentena de 376 filas; otra tabla de motivos/`dw_ready` apunta a 67,837,175 registros sin error y 377 excluidos. Esta diferencia de una fila está registrada como discrepancia histórica de versión; no inventar una conciliación que no esté en la fuente.

## Hallazgos de Data Understanding

- Muchos nulos son estructurales: código de cancelación, causas de retraso y campos de llegada dependen del estado del vuelo.
- El análisis más reciente identifica 972 registros con faltantes de retraso no explicados por cancelación/desvío; 967 pertenecen a 9E en mayo de 2018 y cinco a otros casos. En esos 967: 634 carecen de retraso de salida, 350 de llegada y 17 de ambos. No se imputan ni eliminan sin investigación adicional.
- Hay 186 nulos en `CRSElapsedTime`: 173 vuelos cancelados y 13 desviados; no hay faltantes en vuelos válidos.
- Se reportaron cuatro retrasos ≥15 minutos con causas incompletas, trece filas con cancelación y desvío simultáneos y duplicados según controles diferentes. Mantener en contexto qué regla/artefacto produce cada total.
- El diagnóstico de UTC identifica unos 22.3 millones de desfases sospechosos; 22,172,646 se consideran compatibles con ajuste de 24 horas y 127,228 quedan para revisión. Algunas celdas difieren por seis casos. No asumir que todo está resuelto.
- La tasa K1 anual reportada va de 9.94% (2020, once meses) a 21.85% (2014); 2022 21.08%, 2023 20.56%. El año 2020 no es comparable sin cautela.
- Agregación estacional reportada: junio 23.49%, julio 22.67%, diciembre 21.09%; septiembre 14.82%, noviembre 15.05%, octubre 15.85%. Viernes 20.53%, jueves 20.36%; sábado 16.95%, martes 17.31%. Horas 18:00–20:00 cerca de 26%; 05:00 7.94%. Son agregados que requieren análisis interanual para probar estabilidad.
- Comparación de aerolíneas por grupos ruta-año: DL −3.30 pp en 6,215 grupos; YX −2.53; VX −2.44; B6 +4.32; F9 +3.81; G4 +3.51. Resultado preliminar: confirmar el mínimo de 100 vuelos por grupo y explicar ponderación.
- El ranking de aeropuertos produjo tasas de 93–96%, incompatibles con tasas generales; no incluirlo como hallazgo ni mostrar su gráfica hasta corregir numerador, denominador y agrupación.

## Business Understanding y contradicciones

Para los MD se adoptó una formulación de trabajo de cinco objetivos:

- O1: priorización de aeropuertos por tasa, volumen y severidad de retraso.
- O2: patrones temporales/estacionales.
- O3: comparación entre aerolíneas en rutas y periodos equivalentes.
- O4: clasificación de retraso de llegada ≥15 minutos con datos previos a la salida.
- O5: clasificación de cancelación con datos previos a la salida.

La fuente aún contiene contradicciones: declara cinco objetivos, pero en criterios menciona cumplir cuatro; otra sección describe O1–O4 como análisis descriptivo/temporal/espacial/correlacional y vincula clima/geografía, aunque la lista detallada define O4 predictivo y también existe O5 predictivo. El informe conserva O4=retraso y O5=cancelación por coincidir con las descripciones detalladas y el experimento, pero queda pendiente que el equipo armonice el documento fuente.

Otra contradicción: K8 “programado vs. real” fue retirado por falta de definición/datos, pero el dashboard exige una vista programado vs. real. Aclarar si será vista descriptiva usando tiempos disponibles, sin llamarla KPI activo, o modificar el requisito.

## Modelos predictivos y evaluación

Se compararon baseline, regresión logística, árbol de decisión y Random Forest para los dos objetivos. Partición temporal: train 2013–2021, validación 2022 y test 2023. Transformaciones ajustadas solo con train; umbrales seleccionados mediante F1 en validación y congelados antes del test. Los scores no están calibrados como probabilidades. Muestras: train 600,000, validación 150,000, test 200,000; O4 test tiene 196,847 casos elegibles y 41,745 positivos; O5 test tiene 200,000 casos y 2,658 cancelaciones.

### O4 — retraso de llegada ≥15 minutos

Random Forest seleccionado en validación (F1 0.3909, AP 0.3152, umbral 0.4928). En test: precision 0.2785, recall 0.6573, F1 0.3912, ROC-AUC 0.6361, AP 0.2979. Matriz: TN 84,026; FP 71,076; FN 14,308; TP 27,437. El árbol tuvo mayor recall 0.6818 y AP 0.2982; Random Forest lideró F1/ROC-AUC. La baseline de clase mayoritaria tuvo accuracy 0.7879 pero recall/F1 0.

Lectura: señal predictiva modesta, con alta tasa de falsas alertas (precision ~27.9%). No se ha probado una intervención real ni acordado el costo de falsos positivos/falsos negativos.

### O5 — cancelaciones

Regresión logística seleccionada en validación (F1 0.0876, AP 0.0430, umbral 0.7222). En test: precision 0.0260, recall 0.1313, F1 0.0434, ROC-AUC 0.6181, AP 0.0202. Matriz: TN 184,253; FP 13,089; FN 2,309; TP 349. Árbol con recall 0.4722 pero precision 0.0166 y 74,485 falsas alarmas. Baseline accuracy 0.9867 pero no detecta cancelaciones.

Lectura: precisión muy baja, aproximadamente 38 falsas alarmas por cancelación detectada; no usar para decisiones operativas en el estado actual. Definir umbrales de aceptación, costo de errores, calibración y potencial rediseño.

Las curvas precisión–recall del test ya están insertadas en el informe y en fases Modeling/Evaluation. Para O4 los candidatos superan moderadamente la prevalencia; para O5 quedan próximos a prevalencia de 1.33%.

## Gráficas incluidas en el informe final

`Informe final.md` tiene 13 figuras en orden:

1. Conteo de nulos por variable.
2. Histograma de retrasos de llegada.
3. Boxplot de `ArrDelay`.
4. Porcentaje de vuelos por intervalo de retraso.
5. Media, mediana y rango intercuartílico anual.
6. Curva precisión–recall O4.
7. Curva precisión–recall O5.
8. Media de retraso por mes.
9. Tasa de retraso por mes.
10. Tasa por día de semana.
11. Tasa por hora programada.
12. Media de retraso por aerolínea sin ajuste (marcada como descriptiva, no comparación justa).
13. Diferencia de tasa por aerolínea en grupos ruta-año compartidos (resultado exploratorio).

No se incluyó la gráfica del ranking aeroportuario por falta de validez. Las imágenes están en `tmp/figuras/` y el informe las referencia con rutas relativas.

## Estado de despliegue

La carga histórica en PostgreSQL se reporta completada para los 131 meses disponibles, 67,837,175 filas, 100% del inventario. Octubre 2020 no está en los insumos. No hay evidencia localizada de dashboard publicado, enlace funcional, manual de operación, monitoreo programado ni pruebas con usuarios. La ausencia de coordenadas impide el mapa. Los modelos no están desplegados como servicio.

## Próximos pasos recomendados

1. Abrir primero `tmp/Informe final.md` y las fichas de fase para continuar desde la evidencia existente.
2. Armonizar objetivos O1–O5 y los criterios de aceptación con el grupo/docente; aclarar el conflicto de cuatro vs. cinco objetivos y el papel de clima/geografía.
3. Definir aceptación operativa de O4/O5; valorar costos de error. Mejorar O5 antes de cualquier uso operativo.
4. Corregir y validar O1 (ranking aeroportuario), O3 (mínimo 100 vuelos/grupo y ponderación), y estabilidad de O2 por año.
5. Resolver discrepancia de una fila entre versiones de ETL; documentar cobertura faltante de octubre de 2020.
6. Revisar el diagnóstico UTC y completar coordenadas de aeropuertos si se requiere mapa.
7. Resolver K8 vs. vista programado-real.
8. Si se actualiza el informe, revisar referencias [D1]–[D5], el historial `Control de cambios.md` y la numeración/captions de las 13 figuras.
9. No mover/crear documentos en carpetas existentes: mantener entregables en `tmp/` hasta que se solicite otra ubicación.

## Archivos principales a abrir al migrar

- `tmp/Contexto de continuidad.md` (este resumen).
- `tmp/Informe final.md`.
- `tmp/Control de cambios.md`.
- `tmp/01 Business Understanding.md` a `tmp/06 Deployment.md`.
- `tmp/figuras/`.
