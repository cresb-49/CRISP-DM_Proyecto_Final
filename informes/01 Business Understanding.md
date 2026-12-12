# Fase 1 — Business Understanding

**Proyecto:** Análisis de puntualidad y operaciones aéreas en Estados Unidos, 2013–2023  
**Estado de la fase:** se documentan cinco objetivos de trabajo (O1–O5), KPIs y criterios de aceptación. El ETL y el experimento predictivo ya se ejecutaron con la selección actual de 35 campos; la definición de O4 frente a la referencia a clima/geografía y los umbrales de aceptación predictiva siguen siendo decisiones de alcance por formalizar.
**Fuentes examinadas:** enunciado `Proyecto Final Analisis De Datos.docx.pdf`; `1-Bussines Understandig/Bussines Understandig.docx` (texto extraído temporalmente para revisión); `Guia Informe Final.md`.

## 1. Problema de negocio

La fuente BTS contiene registros mensuales independientes de vuelos. El proyecto identifica la necesidad de consolidarlos para comparar históricamente aerolíneas, aeropuertos y periodos, y apoyar la priorización de auditorías o intervenciones asociadas con puntualidad. No se encontró evidencia de un cliente externo o patrocinador empresarial; los usuarios de negocio se describen como perfiles potenciales de operaciones aéreas y el grupo puede actuar como usuarios de validación académica.

**Decisión que se busca apoyar:** determinar qué aeropuertos, aerolíneas y periodos deben priorizarse considerando frecuencia y severidad de demoras, volumen afectado y causas reportadas.

## 2. Objetivo general

Desarrollar una solución analítica integral y reproducible basada en vuelos BTS de 2013–2023 para identificar patrones temporales y geográficos de puntualidad, comparar el desempeño de aerolíneas y respaldar la priorización operativa mediante un modelo dimensional, indicadores y un dashboard interactivo.

## 3. Objetivos específicos

El documento del proyecto enumera **cinco objetivos específicos**. Para este MD se adopta como formulación de trabajo la definición explícita y detallada de O1–O5 que aparece en el listado más reciente:

| ID | Objetivo de trabajo | Producto analítico previsto |
|---|---|---|
| O1 | Priorizar aeropuertos por incidencia y severidad de retrasos de llegada. | Ranking con tasa, volumen operado y duración media; incluir solo grupos con al menos 100 vuelos válidos. |
| O2 | Describir patrones temporales y estacionales de retrasos. | Comparación por año, mes, día de semana y hora programada. |
| O3 | Comparar aerolíneas en rutas y periodos equivalentes. | Indicadores comparativos por grupos ruta-año compartidos. |
| O4 | Evaluar la clasificación preventiva de retrasos de llegada de al menos 15 minutos usando información disponible antes de la salida programada. | Comparación de clasificadores, baseline, métricas y matriz de confusión con partición temporal. |
| O5 | Evaluar la clasificación de cancelaciones usando información disponible antes de la salida programada. | Comparación de clasificadores, baseline, métricas y matriz de confusión con partición temporal. |

**Inconsistencia conservada para resolución:** otra sección del Business Understanding dice que O1–O4 se abordarán mediante análisis descriptivo, temporal, espacial y correlacional, y vincula el trabajo con clima/geografía. Esa descripción no coincide con el listado específico, que define O4 como predictivo, ni explica claramente el papel de O5. La formulación de trabajo de este documento mantiene O4 = retraso y O5 = cancelación porque coincide con la descripción detallada de ambos objetivos y con el experimento ejecutado [D9]. Esta inconsistencia debe resolverse en la documentación de alcance antes de considerar cerrada la definición del proyecto.

El proyecto solicita al menos cuatro objetivos; como el documento del grupo desarrolla cinco (O1–O5) y ya existe un experimento para O4/O5, este MD registra **cinco objetivos**. No se elimina O5 ni se reduce el alcance sin aprobación del equipo.

## 4. Data Product Canvas consolidado

| Categoría | Contenido registrado o decisión actual |
|---|---|
| Problema | La información mensual fragmentada impide una comparación histórica integrada. |
| Solución | Preparación ETL, modelo dimensional, KPIs, dashboard y evaluación de clasificadores para O4 y O5. El experimento predictivo existe; no equivale a un servicio productivo. |
| Datos | BTS TranStats, 2013–2023. La transformación vigente selecciona 35 campos de 110; el análisis/modelado anterior usó otra versión del conjunto. Falta octubre de 2020. Coordenadas y clima externo no se consideran integrados. |
| Hipótesis | Hay diferencias temporales y entre aeropuertos/aerolíneas en los retrasos; se evaluará si datos previos al vuelo permiten clasificar retrasos y cancelaciones en periodos futuros. |
| Actores | Planificadores de operaciones y gestores aeroportuarios como usuarios potenciales; integrantes/docente como validadores académicos. |
| Acciones | Explorar rankings y tendencias, investigar segmentos priorizados y validar recomendaciones con usuarios operativos. |
| KPIs | K1–K7 definidos. K8 no se considera KPI activo por falta de definición aprobada. Para O4/O5 se reportan precision, recall, F1, ROC-AUC, average precision y matriz de confusión; faltan umbrales de aceptación acordados por el equipo. |
| Baseline/valor | Comparación contra la tasa global y grupos de rutas equivalentes. No hay base de costos que permita estimar ahorros económicos. |
| Riesgos | Falta de octubre 2020, comparabilidad temporal, nulos estructurales, muestras pequeñas, cobertura de fuentes auxiliares y posible fuga de información. |
| Impacto | Facilitar la identificación de hasta diez aeropuertos prioritarios y sustentar tres recomendaciones. El impacto debe validarse con usuarios. |

## 5. KPIs de negocio

| ID | Indicador | Regla documentada | Estado de evidencia |
|---|---|---|---|
| K1 | Tasa de retraso de llegada | M03 / M02 × 100 | Calculado en notebook por año; conciliar con ETL final. |
| K2 | Tasa de puntualidad de llegada | M04 / M02 × 100 | Calculado en notebook por año; conciliar con ETL final. |
| K3 | Duración media de vuelos retrasados | M08 / M03 | Calculado en notebook por año. |
| K4 | Tasa de cancelación | M05 / M07 × 100 | Calculado en notebook por año. |
| K5 | Tasa de desvío | M06 / M07 × 100 | Calculado en notebook por año. |
| K6 | Participación por causa | Minutos de la causa / minutos atribuidos a todas las causas × 100 | Requiere revisar universo elegible y resultados agregados. |
| K7 | Volumen/cobertura válida | M02 y M02 / M01 × 100 | Calculado en notebook por año. |
| K8 | Diferencia programado vs. real | Retirado como KPI activo por falta de datos/definición aprobada. | El dashboard aún pide una vista programado vs. real; aclarar qué campos y visualización cubrirán esa vista sin reactivar K8 como KPI. |

Las métricas M01–M17 y conjuntos T, V, R, P, E y C están definidos en el Business Understanding. Usar estas definiciones como contrato de cálculo para EDA, modelo dimensional y dashboard.

## 6. Criterios de aceptación y plan

Criterios documentados para el producto analítico:

- Presentar al menos tres recomendaciones operativas sustentadas en resultados.
- Aplicar un mínimo de 100 vuelos válidos por grupo en rankings oficiales.
- Conciliar los KPIs del dashboard con las consultas SQL aprobadas.
- Incluir seis vistas: puntualidad por aerolínea, mapa por aeropuerto, distribución de retrasos, programado vs. real, rankings y filtros interactivos.
- Registrar pruebas de usabilidad y resolver el 100% de los bloqueos identificados.
- Mantener ETL, SQL y contenedores reproducibles, con linaje documentado.
- Evaluar clasificadores con train 2013–2021, validación 2022 y test 2023, compararlos con baseline y reportar matrices de confusión y métricas.

**Criterios aún no especificados:** no se establece un valor mínimo aceptable para precision, recall, F1, ROC-AUC o average precision; tampoco se define el costo relativo de falsos positivos y falsos negativos. Por ello, la evaluación de O4/O5 puede describirse, pero la aceptación de los modelos no se puede declarar objetivamente hasta que el equipo acuerde esos umbrales. El resultado actual de O5 es débil y no respalda uso operativo sin una nueva evaluación de utilidad.

**Pendiente de coherencia:** se retiró K8 por falta de datos o definición aprobada, pero se mantiene una vista requerida de programado vs. real. Para mantener la coherencia del informe, la vista debe definirse como descriptiva o retirarse del alcance; no corresponde presentarla como KPI K8 sin una definición aprobada.

El plan estima seis hitos CRISP-DM y 90–140 horas-persona. Las validaciones V1–V6 abarcan alcance, calidad, ETL, modelo dimensional, evaluación y despliegue.

## 7. Actores y roles del equipo

| Rol | Responsables según el documento | Responsabilidad descrita |
|---|---|---|
| Data Administrator | Carlos Pac Flores | Gobernanza, limpieza, catálogo, diccionario, metadatos, versiones y documentación CRISP-DM. |
| BI Analyst | Fernando Ocaña | Modelo dimensional, KPIs, mockups/wireframes y pruebas de usuario. |
| Data Analyst | Randy Sum / Alexis Ovalle | EDA, análisis descriptivo/correlacional, patrones e interpretación. |
| Data Engineering | Mario Cano / Pedro Gordillo | SQL, Docker, ETL, carga masiva y conciliación de conteos. |

## 8. Limitaciones y aspectos no resueltos al cierre

- **Por completar:** Corregir en el documento fuente la sección que describe O1–O4 como análisis descriptivos/correlacionales, para alinearla con O4 predictivo y O5 cancelación o aclarar explícitamente el alcance de clima/geografía.
- **Por completar:** Ratificar formalmente los cinco objetivos O1–O5 y las preguntas de negocio correspondientes.
- **Por completar:** Acordar métricas y umbrales de aceptación para O4/O5, incluyendo el costo de falsos positivos y falsos negativos.
- **Por completar:** Resolver la relación entre K8 retirado y la vista del dashboard programado vs. real.
- **Por completar:** Confirmar el universo exacto de K1 y las medidas M01–M17 como especificación oficial.
- **Por completar:** Identificar validadores reales/académicos y registrar pruebas de usuario cuando se ejecuten.
- **Por completar:** Confirmar fuentes externas efectivamente integradas; no atribuir al análisis actual variables de clima o coordenadas que no entran en el modelo predictivo.

## 9. Revisión y trazabilidad

La formulación O1–O5 y los criterios se revisaron contra `1-Bussines Understandig/Bussines Understandig.docx` y el informe de proyecto. Se mantiene una sola formulación de trabajo: O4 = retraso de llegada ≥15 minutos y O5 = cancelación. La contradicción en el alcance descriptivo/correlacional se conserva como pendiente explícito, en vez de mezclar ambas definiciones.

El análisis de cancelaciones actualizado está documentado en [D10] `2-Data Understanding/02_Analisis_Datos_Parquets.ipynb` (muestra aleatoria del 25%, entrenamiento hasta 2020, validación 2021). Sustituye como referencia descriptiva del resultado O5 al experimento anterior [D9], que se conserva como ejecución histórica separada. No modifica los objetivos de negocio ni constituye aprobación operativa: sus métricas siguen siendo bajas y el notebook tiene una discrepancia entre el texto interpretativo y la salida ejecutada.

## Actualización final a partir del notebook de análisis — 12 de diciembre de 2026

El notebook final [D10] confirma que el proyecto cuenta con resultados descriptivos históricos sobre los Parquet disponibles y con una evaluación exploratoria de cancelaciones que usa variables disponibles antes del despegue. La referencia de puntualidad global es 81.17% entre vuelos operados y 79.35% cuando se incluyen cancelados y desviados en el denominador; la brecha es 1.82 puntos porcentuales. Estos valores aclaran la definición de KPI, pero siguen sujetos a la selección de archivos de la notebook.

El resultado de O5 ejecutado usa un umbral de 0.16 y obtiene precision 0.0255, recall 0.5753, F1 0.0489, ROC-AUC 0.5839 y PR-AUC 0.0254. No hay umbrales de aceptación aprobados por el equipo y la precision es insuficiente para recomendar alertas operativas. O1 tampoco se da por cerrado: el ranking de aeropuertos del notebook presenta tasas incompatibles con los indicadores globales, por lo que debe recalcularse antes de priorizar recursos. [D10]
