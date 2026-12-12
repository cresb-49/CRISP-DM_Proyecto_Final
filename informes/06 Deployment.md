# Fase 6 — Deployment

**Proyecto:** BTS On-Time Performance, 2013–2023  
**Estado (revisión 12-dic-2026):** PostgreSQL conserva evidencia de una carga de 131 meses de una versión anterior de `dw_ready`. El nuevo ETL local no está conciliado ni se ha demostrado que se haya cargado. Dashboard, publicación, manual operativo y aceptación de usuarios no localizados.
**Fuentes examinadas:** enunciado; Business Understanding; `3-Data Preparation/Untitled0.ipynb` (outputs de celdas 76–95); inventario de carpetas `6-Deployment` y raíz del proyecto.

## 1. Objetivo de la fase

Integrar resultados analíticos en un proceso de consulta, publicar los canales de entrega, definir operación y mantenimiento, monitorear calidad/desempeño y documentar la transferencia técnica. La fase debe distinguir entre diseño propuesto y despliegue realmente ejecutado.

## 2. Solución prevista

- Modelo dimensional en PostgreSQL bajo Docker.
- Dashboard interactivo en Looker Studio, Power BI o Tableau; el Business Understanding prioriza Looker Studio.
- Actualización por lotes y documentación de linaje.
- Repositorio GitHub, manual técnico y presentación final de 10–15 minutos.

La actualización [D4] acredita una carga histórica completa del inventario disponible para una generación anterior del dataset. La revisión de las capas locales [D8] encontró `clean` y `cuarentena` sin partición 2022, y un `dw_ready` que conserva ese año sin coincidir con `clean`. Por tanto, no se ha acreditado la carga de la nueva versión. La carpeta `6-Deployment` contiene ahora scripts Docker y de carga, pero no dashboard publicado, URL ni manual operativo completo.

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

## 7. Criterio de salida de fase

La fase se considerará documentada cuando se pueda acceder al tablero según el público definido; los seis elementos mínimos estén implementados; todos los KPIs coincidan con SQL; se haya completado la prueba de despliegue; existan manual y repositorio; y estén asignados responsables de actualización y monitoreo.

## 8. Pendientes auditables

- [ ] Incorporar URL y capturas legibles del dashboard.
- [ ] Registrar resultado de conciliación SQL vs. tablero para cada KPI.
- [ ] Documentar publicación, accesos, Docker, dependencias e instalación.
- [ ] Confirmar disponibilidad del repositorio y dataset final versionado.
- [ ] Adjuntar pruebas de usuarios y resolución de bloqueos.
- [ ] Definir monitoreo, frecuencia de actualización, responsable y rollback.
- [ ] Preparar PDF formal y presentación final cuando fases anteriores estén aprobadas.

## Nota de referencia

La evidencia de PostgreSQL, esquema dimensional, carga piloto y carga histórica anterior proviene de outputs guardados de `3-Data Preparation/Untitled0.ipynb` [D1, D4]. La revisión de las capas locales actuales está documentada en [D8]. No se encontró evidencia de dashboard publicado, URL accesible ni de que la nueva salida ETL haya sido cargada a PostgreSQL.


## Revisión general — 11 de diciembre de 2026

La evidencia de `Untitled0.ipynb` cambió el estado de la base dimensional: la ejecución del pipeline registra **131 meses cargados, 67,837,175 vuelos, cero pendientes y 100.0000% de avance**. El tiempo acumulado reportado es 9,910.34 segundos; la base ocupa 13 GB incluyendo datos e índices, con 928 MB de WAL al cierre. [D4]

Esta carga corresponde a una generación anterior del conjunto. El inventario local mantiene la ausencia de octubre de 2020 y el nuevo ETL no está cerrado: sus archivos `clean`/`cuarentena` actuales no incluyen 2022, mientras que `dw_ready` sí la conserva. No se afirma que esa salida esté desplegada. Tampoco se encontró dashboard publicado, URL accesible, manual operativo, monitoreo programado ni aceptación de usuarios. Los modelos predictivos de [D2] no deben tratarse como servicio productivo: los scores no son probabilidades calibradas, la muestra no equivale a censo y el clasificador de cancelaciones tiene baja precisión.

**Referencia añadida:** [D4] `3-Data Preparation/Untitled0.ipynb`, celdas 99–102.
