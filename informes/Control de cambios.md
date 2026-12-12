# Control de cambios — Informe final CRISP-DM

**Proyecto:** Proyecto Integrador de Análisis de Datos — BTS On-Time Performance 2013–2023  
**Estado:** Revisión general actualizada al 12-dic-2026. Los resultados del nuevo ETL se contrastaron con los Parquet locales y se registraron diferencias de versión y particiones faltantes.
**Ubicación de trabajo:** carpeta `informes/` en la raíz del proyecto.

## Registro de versiones

| Versión | Fecha | Cambio | Evidencia revisada |
|---|---|---|---|
| 0.1 | 10 dic 2026 | Se examinó el enunciado, la guía del informe y los materiales disponibles. Se creó una primera redacción integrada del informe y una matriz de control con requisitos, evidencia y brechas. | PDF del enunciado (9 páginas); `Guia Informe Final.md`; documento Business Understanding; diccionario; notebooks de exploración, ETL y análisis; SQL de vuelos; diagrama estrella. |
| 0.2 | 10 dic 2026 | Se separó la evidencia y el análisis en seis documentos, uno por fase CRISP-DM. El informe final se vinculó como síntesis de esos documentos y se amplió el registro de decisiones y brechas. | Los seis archivos `01`–`06` de fase en esta carpeta `tmp/`, más el informe y este control. |
| 0.3 | 10 dic 2026 | Se incorporaron los outputs del notebook actualizado: validación de `dw_ready`, cobertura Lookup, esquema de 58 campos, falta de coordenadas, dimensiones PostgreSQL y carga piloto de enero de 2013. Se actualizaron las fichas de Data Understanding, Data Preparation, Modeling, Evaluation y Deployment, además del informe; se añadió la nota de referencia [D1]. | `3-Data Preparation/Untitled0.ipynb` (outputs de celdas 8–27, 29–55 y 76–95); `dw_ready_parquet.rar` según notebook; documentos de fase e informe en `tmp/`. |

## Alcance de esta revisión

Se contrastaron los requisitos formales del enunciado con los artefactos existentes. El grupo corresponde al **Grupo 5 (2013–2023)**. El informe adopta las seis fases CRISP-DM solicitadas y usa como unidad central el vuelo individual reportado por BTS.

La revisión fue de los archivos visibles en el proyecto. La ausencia de evidencia en esta carpeta se registra como **no localizada**, no como prueba de que el equipo no haya hecho ese trabajo en otro repositorio o servicio.

La evidencia nueva se leyó de los outputs guardados en `Untitled0.ipynb`; el archivo comprimido de Parquet no se volvió a extraer ni procesar en esta revisión. El informe cita esta fuente como **[D1]** y distingue la salida `dw_ready` de los outputs de ETL anteriores.

## Archivos de trabajo por fase

| Archivo | Contenido que controla |
|---|---|
| `01 Business Understanding.md` | Problema, decisión, objetivos, Canvas, KPIs, actores y criterios de aceptación. |
| `02 Data Understanding.md` | Fuente, inventario, diccionario, cobertura, EDA y calidad. |
| `03 Data Preparation.md` | Flujo ETL, reglas, conteos, checks y cuarentena. |
| `04 Modeling.md` | Modelo estrella y plan/estado de clasificación predictiva. |
| `05 Evaluation.md` | Resultados observados, criterios, límites y decisión de evaluación. |
| `06 Deployment.md` | Requisitos de dashboard, operación, monitoreo y entregables de despliegue. |
| `Informe final.md` | Texto integrado del informe; resume la evidencia descrita en los seis archivos de fase. |
| `Control de cambios.md` | Historial de versiones, trazabilidad y decisiones editoriales. |

## Trazabilidad de requisitos y evidencia

| Fase/requisito del enunciado | Evidencia localizada | Estado para el informe | Acción pendiente |
|---|---|---|---|
| **1. Business Understanding:** problema, usuarios, objetivos, KPIs, metas, restricciones y plan | Documento Business Understanding con contexto, decisión, cinco objetivos, KPIs, roles, riesgos/restricciones, requerimientos y preguntas de negocio | Sustento amplio disponible; requiere resolver contradicciones internas | Alinear el número de objetivos (el cuerpo define O1–O5; algunas secciones del canvas/requisitos hablan de cuatro); confirmar el significado final de O4 y O5. |
| **Data Product Canvas** | Canvas incluido dentro del Business Understanding, con 13 dimensiones | Existe; excede los 10 bloques de la guía y contiene metas/restricciones | Consolidar sus bloques en la estructura de 10 categorías de la guía y conservar los detalles complementarios como notas. |
| **2. Data Understanding:** fuente, cobertura, campos, EDA y calidad | BTS TranStats; `01_exploracion_calidad_v2.ipynb`; `Untitled0.ipynb`; análisis de Parquet; diccionario | `dw_ready`: 67,837,175 filas, esquema uniforme de 58 columnas, 131 meses, cero granularidad/claves básicas inválidas; Lookup completo para aerolíneas/aeropuertos usados | Versionar `dw_ready`; resolver diferencia vs. salida anterior de ETL; incorporar coordenadas; revisar UTC. |
| Inventario y volumen | 11 Parquet anuales; 131 meses y falta octubre de 2020; raw=67,837,552; `dw_ready`=67,837,175 | Conteo actualizado identificado; el resumen anterior del ETL presenta clean=67,837,176/quarantine=376 | Identificar la versión aprobada y hacer que inventario, clean y cuarentena queden conciliados en un único log. |
| Calidad: faltantes, duplicados, reglas y atípicos | Faltantes según estado de vuelo; discrepancias de fechas/horas; duplicados; indicadores; cuarentena; outliers | Reglas descritas, algunas pendientes de auditoría | Precisar cifras finales por motivo y confirmar que la regla aplicada por ETL coincide con la versión aprobada. |
| **3. Data Preparation:** ETL reproducible y dataset limpio | `02_etl.ipynb` y `Untitled0.ipynb`; Parquet versionado `dw_ready` | `dw_ready` suma 67,837,175 y corresponde al conteo sin error; ETL anterior difiere por una fila | Versionar la salida elegida, alinear cuarentena y resumir reglas/UTC en un log reproducible. |
| Variables derivadas y fuentes auxiliares | Variables temporales, zonas horarias y festivos; el documento menciona Lookup, coordenadas y clima | Parcial | Confirmar qué tablas externas sí se integraron, cobertura de cruces y campos efectivamente publicados. No describir clima externo como integrado sin evidencia. |
| **4. Modeling:** modelo dimensional estrella | Diagrama/SQL y `Untitled0.ipynb` | Carga de 67,837,175 hechos de los 131 meses disponibles documentada; faltan octubre 2020 y coordenadas | Conciliar versiones del ETL y completar atributos geográficos para mapa. |
| Modelos predictivos (mínimo de tres modelos candidatos según el enunciado) | Notebook [D2] con baseline y tres algoritmos, train/valid/test temporal, métricas y matrices | Evaluación disponible: desempeño modesto para retrasos y débil para cancelaciones | Acordar umbrales de aceptación, costos de errores y si procede una nueva iteración. |
| **5. Evaluation:** calidad de modelos, KPIs, comparación con objetivos, mejoras | EDA, notebook predictivo [D2] y carga histórica [D4] | Métricas predictivas en test 2023; dashboard y usabilidad sin evidencia | Acordar umbrales y validar utilidad con usuarios. |
| Resultados exploratorios O1–O3 | Notebook `Analisis_Datos_Parquets.ipynb` con agregaciones y narrativas | O2 y O3 utilizables con reservas; O1 contiene cifras internamente incompatibles | Recalcular O1 sobre el conjunto limpio; para O3 aplicar/explicar umbrales por grupo y ponderación; para O2 comprobar estabilidad interanual. |
| **6. Deployment:** dashboard con seis vistas, GitHub, Docker, manual y presentación | PostgreSQL y prueba piloto documentados; dashboard/URL/manual/repositorio no localizados | Infraestructura parcial, no despliegue completo; faltan coordenadas para el mapa | Publicar dashboard, conciliar KPIs, completar geocodificación y documentar operación y pruebas de usuario. |
| Informe formal y referencias APA 7 | Enunciado proporciona cinco referencias base y fuente BTS | Borrador inicial elaborado | Completar metadatos bibliográficos faltantes y citar tablas/figuras/datos de acuerdo con APA 7. |

## Hallazgos que condicionan la redacción

1. **Cobertura:** el periodo asignado es 2013–2023. Se informa la ausencia de octubre de 2020; por tanto, ese año no representa doce meses completos.
2. **Inconsistencia en el ranking de aeropuertos:** el notebook de análisis produce tasas de retraso de 93–96% para los aeropuertos principales, aunque la tasa anual general está entre 9.94% y 21.85%. También muestra volúmenes de aproximadamente 29–48 mil por aeropuerto, insuficientes para representar el acumulado esperado en once años. Esas cifras no se utilizan como hallazgo final hasta revisar el filtro, el universo y la agregación.
3. **Versiones de ETL:** el output anterior informa `Raw = 67,837,552`, `Clean = 67,837,176` y `Cuarentena = 376`; la tabla de motivos, sin embargo, registra 67,837,175 filas sin error y 377 con motivo. El notebook actualizado lee `dw_ready = 67,837,175`. El informe adopta `dw_ready` como la versión preparada analizada y conserva la discrepancia con la salida antigua como tema de versionado; no atribuye una tabla de cuarentena de 377 filas al notebook actualizado.
4. **Definición de objetivos:** el documento contiene cinco objetivos, pero el alcance analítico y algunas notas del Canvas no son totalmente consistentes. O4 aparece asociado a causas/clima y en otra sección a clasificación de retraso; O5 plantea clasificación de cancelación. El informe conserva esta contradicción como decisión pendiente.
5. **Modelos:** esta observación corresponde a la revisión inicial del 10 de diciembre y queda sustituida por la evidencia [D2], con evaluación de cuatro candidatos por objetivo. La precisión baja de O5 limita su posible aplicación.
6. **Resultados de aerolíneas:** la comparación por ruta y año arroja una diferencia media relativa de retrasos de −3.30 puntos porcentuales para DL sobre grupos compartidos, pero aún se debe aplicar el mínimo de 100 vuelos por grupo definido en el Business Understanding y explicitar la ponderación. Se redacta como resultado exploratorio, no como conclusión definitiva.
7. **Datos meteorológicos:** el campo `WeatherDelay` describe minutos de demora atribuidos a meteorología, no mediciones meteorológicas. No se encontró evidencia de unión con clima externo.

## Registro de decisiones editoriales

| Decisión | Criterio |
|---|---|
| No incluir las tasas del ranking O1 como conclusión | Incompatibilidad con las tasas generales; requiere recalcular denominadores/agregación. |
| Describir los resultados O2 como tendencias del periodo | La narración disponible ofrece agregados 2013–2023, no evidencia formal de consistencia año a año. |
| Presentar O3 como comparación preliminar | La comparación controla ruta y año, pero debe verificarse el umbral mínimo de muestra y la agregación. |
| Distinguir alcance de implementación | PostgreSQL contiene los 131 meses disponibles; mapa, dashboard y aceptación de usuarios no están demostrados. |
| Usar diagramas Mermaid en el Markdown | Explican el flujo CRISP-DM y la relación dimensional sin generar archivos de imagen fuera de `tmp/`. |

## Próximas actualizaciones previstas

- Conciliar métricas y conteos a partir del dataset limpio y el SQL final.
- Completar resultados O1–O5 con evidencia reproducible.
- Integrar capturas o imágenes solo cuando agreguen información que no quede clara en una tabla o diagrama.
- Registrar cada modificación posterior con versión, fecha, sección afectada y fuente revisada.
- Incorporar coordenadas y resolver discrepancia de versión/UTC antes de cerrar resultados y mapa.


## Versión 0.4 — Revisión general de fuentes actualizadas (11-12-2026)

### Archivos fuente revisados

- `1-Bussines Understandig/Bussines Understandig.docx` actualizado.
- `Data Sets/Analisis_Datos_Parquets.ipynb` actualizado: nulos de retraso y análisis específico de 9E/2018.
- `3-Data Preparation/10_modelos_predictivos_BTS_prediccion.ipynb` nuevo: clasificación O4 y O5, validación 2022 y test 2023.
- `3-Data Preparation/Untitled0.ipynb` actualizado: optimización del piloto y carga de los 131 meses disponibles a PostgreSQL.
- `1-Bussines Understandig/Bussines Understandig.docx` revisado: cinco objetivos y criterios de aceptación actualizados [D5].

### Cambios aplicados a los artefactos Markdown

- Actualizados los seis documentos CRISP-DM para reflejar evidencia nueva y reemplazar estados previos de “modelado no ejecutado” y “solo piloto de carga”.
- Actualizado `Informe final.md` con resultados de clasificación, limitaciones de los modelos, hallazgos de nulos y carga histórica.
- Añadidas referencias auditables [D2]–[D4] con notebook y celdas de origen.
- Añadido este registro en control de cambios.

### Hallazgos y cautelas registrados

- O4 Random Forest en test 2023: F1 0.3912, recall 0.6573 y precisión 0.2785.
- O5 regresión logística: F1 0.0434, recall 0.1313 y precisión 0.0260; no apta para uso operativo en su estado actual.
- PostgreSQL registra 67,837,175 vuelos de 131 meses (100% del inventario disponible); octubre de 2020 falta en fuente.
- 972 faltantes de retraso pendientes de explicación, 967 concentrados en 9E en mayo de 2018.
- Persisten la discrepancia de una fila entre salidas antiguas del ETL y `dw_ready`, la contradicción textual en objetivos de negocio, las limitaciones del diagnóstico UTC y la falta de evidencia de dashboard/usabilidad.

### Archivos modificados

`01 Business Understanding.md`; `02 Data Understanding.md`; `03 Data Preparation.md`; `04 Modeling.md`; `05 Evaluation.md`; `06 Deployment.md`; `Informe final.md`; `Control de cambios.md`. Todos permanecen en `tmp/`.


## Versión 0.5 — Revisión de carpeta y figuras (12-12-2026)

Se volvió a inventariar `3-Data Preparation`. Los dos notebooks disponibles (`Untitled0.ipynb` y `10_modelos_predictivos_BTS_prediccion.ipynb`) conservan la evidencia ya incorporada en la versión 0.4; no se encontraron archivos nuevos ni cambios posteriores en esa carpeta al momento de esta revisión. Se verificaron las salidas visuales de precisión–recall del notebook predictivo y se exportaron a `tmp/figuras/`. Las curvas se insertaron en `04 Modeling.md`, `05 Evaluation.md` e `Informe final.md`, con pies que describen su lectura y límites.

Archivos de imagen añadidos: `tmp/figuras/modelo_test_2023_1.png` (O4 retrasos) y `tmp/figuras/modelo_test_2023_2.png` (O5 cancelaciones).


## Versión 0.6 — Armonización de Business Understanding (12-12-2026)

Se actualizó `01 Business Understanding.md`: se registran cinco objetivos de trabajo, O4 como clasificación de retrasos ≥15 minutos y O5 como clasificación de cancelaciones; se aclaró la tensión entre retirar K8 y mantener la vista programado vs. real; se especificó el experimento temporal ya realizado y se identificó que faltan umbrales de aceptación predictiva. La contradicción de alcance en el documento fuente permanece como pendiente del equipo.


## Versión 0.7 — Resultados y gráficos predictivos documentados (12-12-2026)

Se ampliaron `04 Modeling.md`, `05 Evaluation.md` e `Informe final.md` con la comparación de baseline, regresión logística, árbol de decisión y Random Forest para retrasos (O4) y cancelaciones (O5), métricas de test 2023, matrices de confusión e interpretación del desbalance. Se conservaron las curvas precisión–recall como figuras de apoyo. Se actualizaron conclusiones y recomendaciones para evitar afirmar que los modelos están listos para operación.


## Versión 0.8 — Gráficas del análisis integradas al informe (12-12-2026)

Se revisaron las figuras ya existentes en `Data Sets/Analisis_Datos_Parquets.ipynb` y el notebook de modelos. Se insertaron en el cuerpo de `Informe final.md` ocho gráficas EDA: faltantes, histograma de retraso, porcentajes por intervalo, distribución anual media/mediana, tasas por mes, día y hora, y comparación relativa de aerolíneas por grupos ruta-año. Se conservaron las dos curvas precisión–recall O4/O5 en Modelado. No se incluyó la gráfica de ranking de aeropuertos porque sus tasas (93–96%) son inconsistentes con las tasas generales y el resultado sigue sin aprobarse. Se documentaron origen y limitaciones de cada figura.


## Versión 0.9 — Revisión del nuevo flujo de preparación (12-12-2026)

Se revisaron `2-Data Understanding/01_Transformacion_CSV_Parquet.ipynb`, el nuevo código de `3-Data Preparation/02_etl.ipynb` y las capas Parquet locales. Se corrigió el inventario a 35 campos y 67,837,552 filas en 131 Parquet mensuales; se identificó que una auditoría duplica el conteo al sumar también los consolidados anuales. La inspección local encontró diez particiones en `clean` y `cuarentena` (sin 2022) y once en `dw_ready`, que mezcla generaciones y no concilia. Se actualizaron las seis fases y el informe para distinguir este estado de la carga PostgreSQL, los gráficos y los modelos de versiones anteriores. Se añadió un diagrama del flujo ETL; no se generó una gráfica cuantitativa nueva con datos no reconciliados.

### Archivos modificados

`01 Business Understanding.md`; `02 Data Understanding.md`; `03 Data Preparation.md`; `04 Modeling.md`; `05 Evaluation.md`; `06 Deployment.md`; `Informe final.md`; `Control de cambios.md`; `Contexto de continuidad.md`.
