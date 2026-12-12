# Fase 6 — Deployment

**Proyecto:** BTS On-Time Performance, 2013–2023  
**Estado de la fase:** el repositorio incluye un pipeline Docker que ejecuta la transformación, la exploración de calidad, el ETL, la generación de un PDF de resultados y la carga por lotes a PostgreSQL/Citus. El ETL actual ya concilia 67,837,504 filas limpias y 48 en cuarentena. No se encontró evidencia de una ejecución integral del pipeline con esta versión, ni de dashboard publicado, pruebas con usuarios o manual operativo completo.
**Fuentes examinadas:** enunciado; Business Understanding; `3-Data Preparation/04_Validacion_y_Carga_Piloto.ipynb` (outputs de celdas 76–95); inventario de carpetas `6-Deployment` y raíz del proyecto.

## 1. Objetivo de la fase

Integrar resultados analíticos en un proceso de consulta, publicar los canales de entrega, definir operación y mantenimiento, monitorear calidad/desempeño y documentar la transferencia técnica. La fase debe distinguir entre diseño propuesto y despliegue realmente ejecutado.

## 2. Solución prevista

- Modelo dimensional en PostgreSQL bajo Docker.
- Dashboard interactivo en Looker Studio, Power BI o Tableau; el Business Understanding prioriza Looker Studio.
- Actualización por lotes y documentación de linaje.
- Repositorio GitHub, manual técnico y presentación final de 10–15 minutos.

El proyecto cuenta con `docker-compose.yml`, `run_pipeline.py` y `load_data.py` para automatizar el flujo desde los notebooks hasta la base. Los outputs históricos acreditan una carga piloto, no una carga completa de la versión actual. Además, el valor predeterminado `TOTAL_HISTORICO` del cargador sigue en 67,837,175, mientras el nuevo `dw_ready` tiene 67,837,504; debe actualizarse o pasarse mediante configuración antes de que la carga automática supere su validación inicial. No se encontró dashboard publicado, URL ni manual operativo completo.

## 3. Requisitos mínimos del dashboard

1. KPI de puntualidad por aerolínea.
2. Mapa geográfico por aeropuerto.
3. Distribución de retrasos.
4. Comparación programado vs. real.
5. Rankings de aerolíneas/aeropuertos.
6. Filtros por fecha, aerolínea y aeropuerto.

Cada ranking debe mostrar tamaño de muestra/cobertura y respetar el mínimo de 100 vuelos válidos definido en Business Understanding. Las tasas se deben conciliar con las consultas SQL aprobadas antes de publicar.

El mapa geográfico no está listo con la dimensión actual: `dim_airport` tiene 396 aeropuertos y los 396 presentan latitud y longitud nulas. Para cumplir este requisito se necesita incorporar y validar coordenadas desde un catálogo geográfico.

## 4. Flujo operativo objetivo

```mermaid
flowchart LR
    A[Actualizar fuente BTS] --> B[Ejecutar ETL y controles]
    B --> C[Cargar modelo dimensional]
    C --> D[Conciliar KPIs SQL y dashboard]
    D --> E[Publicar y monitorear]
```

## 5. Controles operativos por documentar

| Control | Especificación mínima requerida | Evidencia no localizada |
|---|---|---|
| Disponibilidad | Responsable, acceso, URL, permisos y procedimiento ante caída. | URL y manual. |
| Frescura | Frecuencia de actualización y fecha de última carga visible. | Scheduler/log de actualización. |
| Volumen | Alertas por meses faltantes, caída de registros o registros inesperados. | Umbrales/alertas. |
| Calidad | Checks de tipos, nulos estructurales, duplicados, cuarentena y claves huérfanas. | Reporte periódico. |
| Desempeño predictivo | Medición cuando se conozca resultado real; criterio de recalibración/reentrenamiento. | Modelo aún sin resultados localizados. |
| Reversión | Versión anterior del dataset/modelo y pasos para restaurar. | Procedimiento. |
| Seguridad y permisos | Audiencia pública/privada aprobada; datos y credenciales adecuados. | Configuración de publicación. |
| Validación de usuario | Tareas, participantes, problemas, resolución y decisión. | Actas/resultados de prueba. |

## 6. Entregables finales requeridos por el enunciado

- Documento formal CRISP-DM exportado a PDF.
- Modelo estrella: diagrama y SQL.
- Dataset limpio.
- Dashboard Looker Studio compartido en modo público.
- Repositorio GitHub.
- Manual técnico de instalación.
- Presentación final de 10–15 minutos.

## 7. Conclusión de la fase

La automatización local y los componentes de carga están implementados, pero el despliegue analítico no se considera completado. Para cerrar esta fase se requiere ejecutar el pipeline con el conteo vigente, validar la carga integral, publicar el dashboard, conciliar sus KPIs con SQL y documentar accesos, operación, monitoreo y pruebas con usuarios.

## 8. Acciones recomendadas para completar el despliegue

- **Por completar:** Incorporar URL y capturas legibles del dashboard.
- **Por completar:** Registrar resultado de conciliación SQL vs. tablero para cada KPI.
- **Por completar:** Documentar publicación, accesos, Docker, dependencias e instalación.
- **Por completar:** Confirmar disponibilidad del repositorio y dataset final versionado.
- **Por completar:** Adjuntar pruebas de usuarios y resolución de bloqueos.
- **Por completar:** Definir monitoreo, frecuencia de actualización, responsable y rollback.
- **Por completar:** Preparar PDF formal y presentación final cuando fases anteriores estén aprobadas.

## Nota de referencia

La validación de la carga piloto se encuentra en `3-Data Preparation/04_Validacion_y_Carga_Piloto.ipynb`. La automatización de despliegue está descrita en `6-Deployment/README.md`, `run_pipeline.py` y `load_data.py`. La auditoría del ETL actual se documenta en `3-Data Preparation/02_etl.ipynb`; no se encontró evidencia de una carga integral actual ni de dashboard publicado o validación con usuarios.


## Antecedente de carga histórica

Una ejecución anterior registró 67,837,175 vuelos distribuidos en los 131 meses disponibles, con 100% de avance. Ese resultado corresponde a una generación anterior de `dw_ready`; no acredita la carga del conjunto actual de 67,837,504 filas. La ausencia de octubre de 2020 se mantiene en ambas versiones.

## Actualización final de resultados que deben exponerse — 12 de diciembre de 2026

El notebook final [D10] añade cifras para el informe y futuras vistas del tablero: puntualidad global válida de 81.17%, puntualidad penalizada de 79.35%, tasas temporales agregadas y distribución de causas. Antes de publicar estos indicadores, se debe fijar una única definición de denominador y reproducirlos en SQL sobre la versión elegida del modelo. La discrepancia del ranking aeroportuario y la lectura potencialmente duplicada de archivos mensuales/anuales impiden publicar O1 como ranking oficial.

El modelo de cancelaciones de [D10] alcanza recall de 57.53% y precision de 2.55% con el umbral seleccionado. Si se muestra en el dashboard, debe etiquetarse como experimento y no emitir alertas operativas; además, deben corregirse las diferencias entre la salida ejecutada y la conclusión escrita en la notebook. Esta actualización no cambia el estado de despliegue: siguen sin localizarse URL de tablero, carga integral actual en PostgreSQL ni pruebas de usuarios.

**[D10]** `2-Data Understanding/02_Analisis_Datos_Parquets.ipynb`, referencia final para los resultados exploratorios y el experimento actualizado de O5.
