# Contexto de continuidad — Proyecto Final CRISP-DM

**Actualizado:** 12 de diciembre de 2026  
**Proyecto:** puntualidad y operaciones aéreas BTS, 2013–2023  
**Documentos de trabajo:** `informes/`  
**Estado vigente:** véanse primero `02 Data Understanding.md`, `03 Data Preparation.md` y la sección final de `Informe final.md`.

## Situación de los datos

- `2-Data Understanding/01_Transformacion_CSV_Parquet.ipynb` selecciona 35 de las 110 columnas originales y genera Parquet mensuales y consolidados anuales.
- Hay 131 Parquet mensuales (67,837,552 filas); falta octubre de 2020. No sumar los mensuales y anuales juntos: la auditoría recursiva del notebook los cuenta dos veces y reporta 135,675,104.
- El nuevo `3-Data Preparation/02_etl.ipynb` contiene reglas de transformación, pero no outputs guardados de una ejecución completa.
- Estado local leído el 12-dic-2026: `clean` tiene 10 particiones (61,108,386 filas); `cuarentena`, 10 (41 filas); ambas carecen de 2022. `dw_ready` tiene 11 particiones (67,837,518 filas) y conserva 2022 sin una salida `clean` correspondiente. Las capas no concilian.
- No usar una cifra actual como dataset final ni atribuirle la carga histórica de PostgreSQL. La carga de 67,837,175 registros reportada en `Untitled0.ipynb` corresponde a una generación previa de `dw_ready` de 58 columnas; el nuevo flujo parte de 35 campos.

## Resultados de versiones anteriores

- El EDA reportó tendencias anuales, mensuales, semanales y horarias; O1 (ranking aeroportuario) no es válido todavía por tasas de 93–96% incompatibles con los agregados.
- El experimento `10_modelos_predictivos_BTS_prediccion.ipynb`, RUN_ID `20261211T073650_883646Z`, entrenó con 2013–2021, validó con 2022 y probó con 2023. O4 Random Forest: F1 0.3912, recall 0.6573 y precisión 0.2785. O5 regresión logística: F1 0.0434, recall 0.1313 y precisión 0.0260; no apta para decisiones operativas en su estado actual.
- Estos EDA, métricas y gráficos no se han recalculado sobre las capas locales nuevas. Las imágenes existentes están en `informes/figuras/` y se referencian desde los documentos de informe.
- PostgreSQL conserva evidencia de carga histórica de la versión anterior; no se demostró carga de la salida nueva. No hay evidencia localizada de dashboard publicado, pruebas con usuarios ni manual operativo completo.

## Instrucciones para continuar

1. Completar las 11 particiones de `clean`, `cuarentena` y `dw_ready` con una ejecución identificable, sin mezclar archivos antiguos.
2. Confirmar `raw = clean + cuarentena`, `clean = dw_ready`, columnas, conteos por año/mes y motivos de cuarentena; guardar los outputs del notebook.
3. Decidir qué versión usará PostgreSQL, EDA y predicción; volver a cargar/recalcular lo que corresponda y documentar el cambio de esquema.
4. Mantener visible la ausencia de octubre de 2020, resolver O1, verificar el mínimo de 100 vuelos/grupo en O3, revisar UTC/coordenadas y aclarar K8.
5. Al modificar entregables, actualizar `Control de cambios.md`. Reutilizar gráficas solo si se etiqueta correctamente su dataset/version; no construir nuevas figuras cuantitativas con capas no reconciliadas.

## Documentos vigentes

- `01 Business Understanding.md` — objetivos y criterios, con decisiones de alcance pendientes.
- `02 Data Understanding.md` — fuente, inventario, limitaciones y discrepancias actuales.
- `03 Data Preparation.md` — flujo ETL y estado de las capas.
- `04 Modeling.md` — esquema dimensional y experimento predictivo anterior.
- `05 Evaluation.md` — evaluación anterior, con reservas de versión.
- `06 Deployment.md` — estado de PostgreSQL y entregables de despliegue pendientes.
- `Informe final.md` — síntesis CRISP-DM y actualización vigente de preparación.
- `Control de cambios.md` — historial, versión 0.9.
