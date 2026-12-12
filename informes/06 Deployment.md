# Fase 6 — Deployment

**Proyecto:** BTS On-Time Performance, 2013–2023  
**Estado (revisión 11-dic-2026):** PostgreSQL registra carga de los 131 meses disponibles. Dashboard, publicación, manual operativo y aceptación de usuarios no localizados.  
**Fuentes examinadas:** enunciado; Business Understanding; `3-Data Preparation/Untitled0.ipynb` (outputs de celdas 76–95); inventario de carpetas `6-Deployment` y raíz del proyecto.

## 1. Objetivo de la fase

Integrar resultados analíticos en un proceso de consulta, publicar los canales de entrega, definir operación y mantenimiento, monitorear calidad/desempeño y documentar la transferencia técnica. La fase debe distinguir entre diseño propuesto y despliegue realmente ejecutado.

## 2. Solución prevista

- Modelo dimensional en PostgreSQL bajo Docker.
- Dashboard interactivo en Looker Studio, Power BI o Tableau; el Business Understanding prioriza Looker Studio.
- Actualización por lotes y documentación de linaje.
- Repositorio GitHub, manual técnico y presentación final de 10–15 minutos.

La evidencia inicial documentaba dimensiones y piloto de enero de 2013; la actualización [D4] acredita la carga histórica completa del inventario disponible, aunque no un dashboard desplegado. La carpeta `6-Deployment` no contiene artefactos visibles y no se encontró URL del tablero en los documentos revisados.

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

La evidencia de PostgreSQL, esquema dimensional, carga de dimensiones y lote piloto se extrajo de outputs guardados en `3-Data Preparation/Untitled0.ipynb`, celdas 76–95. El lote corresponde únicamente a enero de 2013; no se encontró evidencia de dashboard publicado o carga completa de hechos. Citar como **[D1]**.


## Revisión general — 11 de diciembre de 2026

La evidencia de `Untitled0.ipynb` cambió el estado de la base dimensional: la ejecución del pipeline registra **131 meses cargados, 67,837,175 vuelos, cero pendientes y 100.0000% de avance**. El tiempo acumulado reportado es 9,910.34 segundos; la base ocupa 13 GB incluyendo datos e índices, con 928 MB de WAL al cierre. [D4]

Este despliegue corresponde a la carga de datos en PostgreSQL. No constituye evidencia de dashboard publicado, URL accesible, manual operativo, monitoreo programado ni aceptación de usuarios. La cobertura sigue limitada a los archivos disponibles (falta octubre 2020). Los modelos predictivos generan artefactos y predicciones de test en la ejecución [D2], pero no deben tratarse como servicio productivo: los scores no son probabilidades calibradas, la muestra no equivale a censo y el clasificador de cancelaciones tiene baja precisión.

**Referencia añadida:** [D4] `3-Data Preparation/Untitled0.ipynb`, celdas 99–102.
