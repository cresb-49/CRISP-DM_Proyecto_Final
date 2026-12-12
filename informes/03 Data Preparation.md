# Fase 3 — Data Preparation

**Proyecto:** BTS On-Time Performance, 2013–2023  
**Estado (revisión 11-dic-2026):** `dw_ready` contiene 67,837,175 filas; PostgreSQL registra la carga de los 131 meses disponibles. Octubre de 2020 falta en las fuentes y persiste una discrepancia de una fila entre versiones previas del ETL.  
**Fuentes examinadas:** `3-Data Preparation/02_etl.ipynb`, `01_exploracion_calidad_v2.ipynb`, `Untitled0.ipynb`, `dw_ready_parquet.rar` (outputs de extracción y lectura) y el inventario de datos.

## 1. Objetivo de la fase

Transformar registros BTS mensuales en un conjunto consistente, reproducible y trazable que pueda alimentar análisis y el modelo dimensional. La salida declarada es Parquet particionado por año y una cuarentena con motivo de exclusión.

## 2. Flujo de transformación documentado

1. Inventariar archivos CSV y verificar que cada año tenga los meses esperados.
2. Cargar campos como texto y conservar `archivo_origen`.
3. Convertir fechas, indicadores, códigos, horas y medidas a sus tipos analíticos; los campos vacíos se convierten en `NULL`.
4. Normalizar textos y validar fechas contra año/mes/día de semana.
5. Aplicar reglas de integridad: campos esenciales, origen distinto a destino, distancia positiva, estado válido y compatibilidad de cancelación/código/desvío.
6. Validar que los flags `DepDel15` y `ArrDel15` concuerden con los minutos reportados.
7. Separar filas válidas (`clean`) y filas con motivo de error (`cuarentena`).
8. Derivar variables temporales, asignar zona horaria de origen/destino y crear información de festivos federales de EE. UU.
9. Exportar el conjunto limpio a Parquet por año.
10. Ejecutar checks de conteos, reglas de calidad y diagnósticos UTC.

```mermaid
flowchart LR
    A[CSV BTS] --> B[Inventario y carga raw]
    B --> C[Tipado y normalización]
    C --> D[Validación de reglas]
    D --> E[Parquet clean por año]
    D --> F[Cuarentena con motivo]
    E --> G[Análisis y modelo dimensional]
```

## 3. Reglas y tratamientos reportados

| Condición | Tratamiento documentado |
|---|---|
| `2400` en campos de hora | Convertir a `00:00`; evaluar cruce de fecha al estandarizar zonas horarias. |
| Nulos estructurales | Conservar como `NULL`; no imputar cero a causas de demora ni datos de llegada no aplicables. |
| Vuelo normal con llegada incompleta | Cuarentena `vuelo_normal_incompleto`. |
| Cancelado y desviado a la vez | Cuarentena `cancelado_y_desviado`. |
| Duplicado de una clave de vuelo | Conservar la copia operativa más completa según regla ETL; el resto a cuarentena. |
| Vuelo retrasado con causas incompletas | Cuarentena `retraso_sin_causas`; no inferir ni repartir minutos. |
| Distancia nula/no positiva y campos esenciales faltantes | Cuarentena por regla de validación. |
| Outliers plausibles | Conservar; no aplicar IQR de forma automática a retrasos asimétricos. Revisar taxis extremos. |
| Zona horaria | Asignación por aeropuerto y excepciones documentadas; revisar consistencia antes de análisis UTC. |
| Festivos | Incorporar calendario de festivos federales estadounidenses para el periodo. |

## 4. Conteos reportados

| Métrica | Filas |
|---|---:|
| Raw | 67,837,552 |
| Clean | 67,837,176 |
| Cuarentena | 376 |
| Clean + cuarentena | 67,837,552 |
| Cuarentena / raw | 0.0006% (redondeado en el notebook) |

El check del ETL anterior `raw = clean + cuarentena` aparece exitoso. Su tabla de motivos, sin embargo, registra 67,837,175 filas sin error y 377 con motivo, incompatible con clean=67,837,176 y cuarentena=376.

El notebook actualizado valida otro artefacto, **`dw_ready`**, con 67,837,175 filas en 11 Parquet anuales. Ese total coincide con el conteo “sin error” y, al restarlo de raw=67,837,552, implica 377 filas no incluidas. Por lo tanto, la discrepancia parece corresponder a versiones/salidas diferentes: para los análisis posteriores se debe identificar y versionar explícitamente `dw_ready` como conjunto analítico vigente, y corregir el resumen antiguo antes de usarlo como evidencia de liberación. No se encontró en esta revisión una tabla de cuarentena paralela vinculada de manera inequívoca a esta versión.

## 4.1 Validaciones nuevas sobre `dw_ready`

El notebook `Untitled0.ipynb` reporta:

- 11 particiones Parquet anuales entre 2013 y 2023, total 67,837,175 registros y tamaño aproximado de 3.36 GiB.
- 131 meses disponibles; octubre de 2020 ausente.
- 58 columnas con esquema idéntico en los 11 archivos.
- Cero registros con granularidad `Flights != 1` y cero claves básicas inválidas en el control mensual.
- 21 aerolíneas y 396 aeropuertos utilizados, con 100% de correspondencia con los catálogos Lookup.
- Calendario de 4,017 fechas validado, sin diferencias en año, mes, día, semana, trimestre o indicador de festivo.

El notebook también registra 66,312,441 vuelos válidos, 1,364,347 cancelados y 160,387 desviados. Estos estados suman el total de `dw_ready`.

## 5. Checks y diagnósticos registrados

La salida del ETL reporta cero para fecha nula, origen igual a destino, estados contradictorios dentro de clean, cancelación incoherente, vuelo normal sin retraso, retraso sin causas, aeropuertos sin zona horaria, feriado inválido y duplicados. Estos checks se refieren a la vista/carpeta procesada por el notebook y requieren conservar el log de ejecución reproducible.

El diagnóstico de horas UTC registra:

- 0 vuelos sin zona horaria.
- 0 llegadas reales antes de salidas reales.
- 138 casos de llegada programada UTC antes de salida programada UTC.
- 1 duración real superior a 24 horas.
- 0 diferencias superiores a un minuto entre retraso de salida y desfase UTC medido por la regla aplicada.

El notebook actualizado amplía este diagnóstico: identifica alrededor de 22.3 millones de desfases de salida/llegada sospechosos (≤−720 minutos); de 22,299,874 casos evaluados para llegada, 22,172,646 son compatibles con sumar 24 horas y 127,228 quedan para revisar. Dos celdas difieren por seis casos en el total sospechoso. En el piloto de enero de 2013, el registro de carga marca 56 horarios programados UTC incompletos y 1,190 vuelos operados sin hora real UTC.

Estos conteos no deben interpretarse directamente como errores de retraso: el notebook contrasta horarios locales y UTC y algunos desfases reflejan cruces de medianoche. La regla de conversión, el grupo restante por revisar y la diferencia de seis casos deben documentarse antes de aprobar la estandarización.

## 6. Supuestos y limitaciones

- El ETL trabaja con los 131 archivos disponibles; octubre de 2020 no está en la cobertura observada.
- El ETL de horas necesita documentar el tratamiento de medianoche, cambios de fecha y zonas horarias.
- El documento de negocio menciona coordenadas, Lookups y clima como fuentes; el notebook revisado demuestra la generación de zonas horarias y festivos, pero no prueba una integración meteorológica externa ni la completitud de Lookup.
- La clasificación de duplicados en el notebook de calidad y en otros análisis usa criterios diferentes; la regla final debe ser única y versionada.

## 7. Evidencia que debe anexarse al informe final

- Versión/hash de archivos de entrada y lista de archivos por mes.
- Log de ejecución ETL y parámetros de entorno.
- Tabla de conteos por año, mes, clean y motivo de cuarentena.
- Conciliación exacta raw = clean + quarantine y explicación de la fila discrepante.
- Reglas de calidad ejecutadas, resultados de checks y excepciones UTC.
- Ruta/versionado del Parquet final y relación con las tablas de dimensiones.

## 8. Pendientes auditables

- [ ] Corregir o explicar diferencia de una fila entre motivos y conjuntos de salida.
- [ ] Reconciliar conteos del inventario con otros notebooks y Parquet.
- [ ] Confirmar el tratamiento definitivo de 138 scheduled UTC y un vuelo >24 h.
- [ ] Verificar si las zonas horarias y festivos se exportan realmente al dataset final.
- [ ] Confirmar fuentes externas integradas y su cobertura de cruce.
- [ ] Alinear criterio de deduplicación con Data Understanding y el modelo estrella.
- [ ] Marcar `dw_ready` como versión de análisis si esa es la aprobada y actualizar el ETL para que produzca el mismo conteo de 67,837,175.
- [x] Registrar evidencia de carga de los 131 meses disponibles; conciliar formalmente conteos entre versiones del ETL.
- [ ] Completar validación de fechas/horas UTC, incluyendo desfases sospechosos, 127,228 casos sin explicación y la diferencia de seis registros.

## Nota de referencia

La validación de archivos, esquema, registros, cobertura y UTC se extrajo de outputs guardados en `3-Data Preparation/Untitled0.ipynb` (celdas 8–27). La evidencia de dimensiones y carga piloto se detalla en `tmp/04 Modeling.md`. El conjunto comprimido asociado es `3-Data Preparation/dw_ready_parquet.rar`; no se volvió a descomprimir en esta revisión. Citar en el informe como **[D1]**.


## Revisión general — 11 de diciembre de 2026

La notebook de preparación ahora documenta una **carga histórica completa en PostgreSQL**. El inventario reporta 131 meses disponibles y 67,837,175 vuelos; al cierre, los 131 meses figuran cargados y 67,837,175 filas completadas (100%). El almacenamiento reportado es 12 GB de datos, 1,453 MB de índices, 13 GB de base de datos y 928 MB de WAL. La optimización de tipos en el piloto de enero de 2013 confirmó conversiones sin valores inválidos, preservación de las 509,519 filas y cero pérdida. [D4]

La revisión debe diferenciar carga confirmada de cobertura temporal: **octubre de 2020 no está en los archivos fuente**, por lo que el 100% se refiere a los 131 meses disponibles, no a los 132 meses calendario esperados. Continúa vigente la discrepancia histórica de una fila entre el resumen ETL antiguo y `dw_ready` (67,837,175) hasta versionar formalmente la salida. El diagnóstico UTC identifica ajustes de horario y casos incompletos; no se debe usar como si todos los timestamps quedaran validados sin reservas.

**Referencia añadida:** [D4] `3-Data Preparation/Untitled0.ipynb`, celdas 97–102 (optimización, carga mensual y resumen final).

## Revisión de carpeta — 12 de diciembre de 2026

Se volvió a revisar el inventario de `3-Data Preparation`. Los notebooks `Untitled0.ipynb` y `10_modelos_predictivos_BTS_prediccion.ipynb` ya estaban considerados en la revisión anterior y no presentan contenido adicional que cambie los conteos o conclusiones registrados en la fase. Por ello se mantienen los resultados y limitaciones descritos arriba. Las figuras exportadas desde el notebook predictivo se documentan en las fases de Modeling y Evaluation.
