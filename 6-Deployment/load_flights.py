#!/usr/bin/env python3
"""Carga por lotes de los Parquet preparados a PostgreSQL/Citus.

Requiere que el modelo dimensional y los catálogos ya estén creados y poblados.
"""

import os
import psycopg


def get_connection():
    password = os.getenv("DB_PASSWORD")
    if not password:
        raise RuntimeError("Define DB_PASSWORD en el entorno antes de ejecutar el ETL")
    return psycopg.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "15433")),
        dbname=os.getenv("DB_NAME", "bts_analytics"),
        user=os.getenv("DB_USER", "bts_admin"),
        password=password,
        connect_timeout=15,
        application_name="bts_etl",
    )


def main():
    from pathlib import Path
    from tempfile import TemporaryDirectory
    from time import perf_counter
    from calendar import monthrange
    from psycopg.types.json import Jsonb

    import hashlib
    import duckdb
    import pandas as pd

    # ==========================================================
    # 1. CONFIGURACIÓN GENERAL
    # ==========================================================

    DW_READY = Path(os.getenv("DW_READY", Path(__file__).resolve().parents[1] / "3-Data Preparation" / "dw_ready"))

    TOTAL_HISTORICO = int(os.getenv("TOTAL_HISTORICO", "67837175"))
    TOTAL_MESES = int(os.getenv("TOTAL_MESES", "131"))

    # Inicialmente cargar únicamente el siguiente mes.
    MAX_MESES = int(os.getenv("MAX_MESES", "12"))

    COLUMNAS_SMALLINT = [
        "dep_delay_minutes",
        "arr_delay_minutes",
        "taxi_out",
        "taxi_in",
        "actual_elapsed_time",
        "air_time",
        "distance",
        "total_add_g_time",
        "longest_add_g_time",
        "carrier_delay",
        "weather_delay",
        "nas_delay",
        "security_delay",
        "late_aircraft_delay"
    ]

    COLUMNAS_FACT = [
        "fecha_id",
        "airline_id",
        "origin_airport_id",
        "destination_airport_id",
        "flight_number",
        "crs_dep_time",
        "dep_time",
        "crs_arr_time",
        "arr_time",
        "first_dep_time",
        "crs_dep_utc",
        "dep_utc",
        "crs_arr_utc",
        "arr_utc",
        "dep_delay_minutes",
        "arr_delay_minutes",
        "dep_del15",
        "arr_del15",
        "categoria_retraso",
        "cancelled",
        "diverted",
        "cancellation_code",
        "estado_vuelo",
        "taxi_out",
        "taxi_in",
        "actual_elapsed_time",
        "air_time",
        "distance",
        "total_add_g_time",
        "longest_add_g_time",
        "flights",
        "carrier_delay",
        "weather_delay",
        "nas_delay",
        "security_delay",
        "late_aircraft_delay",
        "archivo_origen_id"
    ]

    assert len(COLUMNAS_FACT) == 37

    rutas = sorted(
        str(p)
        for p in DW_READY.rglob("*.parquet")
    )

    assert rutas, f"No se encontraron archivos Parquet en {DW_READY}"

    cache_hashes = {}


    # ==========================================================
    # 2. FUNCIONES AUXILIARES
    # ==========================================================

    def mostrar(titulo, df):

        print("\n" + "=" * 90)
        print(titulo)
        print("=" * 90)
        print(df.to_string(index=False))


    def consultar_pg(consulta, params=None):

        with get_connection() as conn:

            with conn.cursor() as cur:

                cur.execute(consulta, params)

                return pd.DataFrame(
                    cur.fetchall(),
                    columns=[c.name for c in cur.description]
                )


    def crear_duckdb():

        db = duckdb.connect()

        db.execute("SET threads = 2")
        db.execute("SET memory_limit = '2GB'")
        db.execute("SET TimeZone = 'UTC'")

        return db


    def obtener_hash(archivo):

        archivo = Path(archivo)

        if archivo not in cache_hashes:

            with archivo.open("rb") as f:

                cache_hashes[archivo] = (
                    hashlib.file_digest(
                        f, "sha256"
                    ).hexdigest()
                )

        return cache_hashes[archivo]


    # ==========================================================
    # 3. INVENTARIO HISTÓRICO
    # ==========================================================

    db = crear_duckdb()

    try:

        db.read_parquet(
            rutas,
            hive_partitioning=False
        ).create_view("historico")

        inventario = db.execute("""
            SELECT
                anio,
                mes,
                COUNT(*) AS esperados
            FROM historico
            GROUP BY anio, mes
            ORDER BY anio, mes
        """).df()

    finally:

        db.close()

    assert len(inventario) == TOTAL_MESES

    assert (
        inventario["esperados"].sum()
        == TOTAL_HISTORICO
    )

    assert not inventario.duplicated(
        ["anio", "mes"]
    ).any()

    print("Inventario histórico: CORRECTO")
    print("Meses disponibles:", len(inventario))
    print(
        "Vuelos disponibles:",
        f"{TOTAL_HISTORICO:,}"
    )


    # ==========================================================
    # 4. IDENTIFICAR MESES PENDIENTES
    # ==========================================================

    auditados = consultar_pg("""
        SELECT
            anio,
            mes,
            registros_esperados,
            registros_cargados
        FROM audit.etl_batches
        ORDER BY anio, mes
    """)

    control = inventario.merge(
        auditados,
        on=["anio", "mes"],
        how="outer",
        indicator=True
    )

    assert not (
        control["_merge"] == "right_only"
    ).any(), "Existen meses auditados sin fuente"

    confirmados = control[
        control["_merge"] == "both"
    ]

    assert (
        confirmados["esperados"]
        == confirmados["registros_cargados"]
    ).all()

    assert (
        confirmados["esperados"]
        == confirmados["registros_esperados"]
    ).all()

    pendientes = control[
        control["_merge"] == "left_only"
    ].copy()

    pendientes = pendientes.sort_values(
        ["anio", "mes"]
    )

    mostrar(
        "MESES YA CARGADOS",
        auditados
    )

    mostrar(
        "PRÓXIMOS MESES A CARGAR",
        pendientes[
            ["anio", "mes", "esperados"]
        ].head(MAX_MESES)
    )

    print("Meses pendientes:", len(pendientes))


    # ==========================================================
    # 5. FUNCIÓN PRINCIPAL DE CARGA MENSUAL
    # ==========================================================

    def cargar_mes(anio, mes, esperados):

        inicio = perf_counter()

        anio = int(anio)
        mes = int(mes)
        esperados = int(esperados)

        periodo = f"{anio}-{mes:02d}"

        fecha_inicio = (
            anio * 10000 + mes * 100 + 1
        )

        fecha_fin = (
            anio * 10000
            + mes * 100
            + monthrange(anio, mes)[1]
        )

        print("\n" + "=" * 90)
        print(f"PROCESANDO PERÍODO {periodo}")
        print("=" * 90)

        archivos = sorted(
            (DW_READY / f"año={anio}")
            .rglob("*.parquet")
        )

        assert archivos, (
            f"No existen archivos para {anio}"
        )

        fuentes = [
            {
                "archivo": archivo.name,
                "sha256": obtener_hash(archivo)
            }
            for archivo in archivos
        ]

        db = crear_duckdb()

        try:

            db.read_parquet(
                [str(p) for p in archivos],
                hive_partitioning=False
            ).filter(
                f"anio = {anio} AND mes = {mes}"
            ).create_view("piloto")


            # ==================================================
            # 6. VALIDAR EL LOTE ANTES DE INSERTAR
            # ==================================================

            total, fechas_invalidas = db.execute(f"""
                SELECT
                    COUNT(*),

                    COUNT(*) FILTER (
                        WHERE fecha IS NULL
                           OR YEAR(fecha) <> {anio}
                           OR MONTH(fecha) <> {mes}
                    )

                FROM piloto
            """).fetchone()

            assert total == esperados
            assert fechas_invalidas == 0

            duplicados = db.execute("""
                SELECT COALESCE(SUM(cantidad - 1), 0)

                FROM (
                    SELECT
                        fecha,
                        TRIM(codigo_aerolinea),
                        flight_number,
                        origin_bts_airport_id,
                        dest_bts_airport_id,
                        crs_dep_time,
                        COUNT(*) AS cantidad

                    FROM piloto

                    GROUP BY ALL

                    HAVING COUNT(*) > 1
                )
            """).fetchone()[0]

            assert duplicados == 0, (
                f"Duplicados detectados: {duplicados}"
            )

            identificadores_invalidos = db.execute("""
                SELECT COUNT(*)

                FROM piloto

                WHERE flight_number IS NULL
                   OR TRIM(flight_number) = ''
                   OR crs_dep_time IS NULL
                   OR flights IS DISTINCT FROM 1
                   OR origin_bts_airport_id =
                      dest_bts_airport_id
            """).fetchone()[0]

            assert identificadores_invalidos == 0

            condiciones = []

            for c in COLUMNAS_SMALLINT:

                condiciones.append(f"""
                    (
                        {c} IS NOT NULL
                        AND (
                            NOT isfinite({c})
                            OR {c} < -32768
                            OR {c} > 32767
                            OR {c} <> TRUNC({c})
                        )
                    )
                """)

            condicion = " OR ".join(condiciones)

            invalidos = db.execute(f"""
                SELECT COUNT(*)
                FROM piloto
                WHERE {condicion}
            """).fetchone()[0]

            assert invalidos == 0, (
                "Valores incompatibles con SMALLINT"
            )

            print(
                f"Registros del lote: {total:,}"
            )

            print("Duplicados: 0")
            print("Conversiones SMALLINT: CORRECTO")


            # ==================================================
            # 7. CONECTAR CON POSTGRESQL
            # ==================================================

            with get_connection() as conn:

                with conn.cursor() as cur:

                    cur.execute(
                        "SET LOCAL TIME ZONE 'UTC'"
                    )

                    cur.execute(
                        "SET LOCAL lock_timeout = '30s'"
                    )

                    cur.execute("""
                        LOCK TABLE dw.fact_flights
                        IN SHARE ROW EXCLUSIVE MODE
                    """)

                    cur.execute("""
                        SELECT registros_cargados
                        FROM audit.etl_batches
                        WHERE anio = %s
                          AND mes = %s
                    """, (anio, mes))

                    existente = cur.fetchone()

                    if existente is not None:

                        assert existente[0] == esperados

                        print("Mes ya cargado. OMITIDO")

                        return {
                            "periodo": periodo,
                            "registros": existente[0],
                            "estado": "Omitido"
                        }

                    cur.execute("""
                        SELECT COUNT(*)
                        FROM dw.fact_flights
                        WHERE fecha_id BETWEEN %s AND %s
                    """, (
                        fecha_inicio,
                        fecha_fin
                    ))

                    assert cur.fetchone()[0] == 0, (
                        "Existen registros sin auditoría"
                    )


                    # ==========================================
                    # 8. OBTENER DIMENSIONES Y CATÁLOGO
                    # ==========================================

                    cur.execute("""
                        LOCK TABLE
                            dw.dim_fecha,
                            dw.dim_airline,
                            dw.dim_airport,
                            audit.archivos_origen
                        IN SHARE MODE
                    """)

                    dimensiones = {
                        "fechas_pg": """
                            SELECT fecha_id, fecha
                            FROM dw.dim_fecha
                        """,

                        "aerolineas_pg": """
                            SELECT
                                airline_id,
                                codigo_aerolinea
                            FROM dw.dim_airline
                        """,

                        "aeropuertos_pg": """
                            SELECT
                                airport_id,
                                bts_airport_id
                            FROM dw.dim_airport
                        """,

                        "archivos_pg": """
                            SELECT
                                archivo_origen_id,
                                archivo_origen
                            FROM audit.archivos_origen
                        """
                    }

                    for nombre, consulta in (
                        dimensiones.items()
                    ):

                        cur.execute(consulta)

                        df = pd.DataFrame(
                            cur.fetchall(),
                            columns=[
                                c.name
                                for c in cur.description
                            ]
                        )

                        db.register(nombre, df)


                    # ==========================================
                    # 9. RESOLVER CLAVES FORÁNEAS
                    # ==========================================

                    db.execute("""
                        CREATE TEMP TABLE base AS

                        SELECT
                            ROW_NUMBER() OVER () AS rid,

                            f.fecha_id,
                            a.airline_id,

                            o.airport_id
                                AS origin_airport_id,

                            d.airport_id
                                AS destination_airport_id,

                            ar.archivo_origen_id,

                            p.*

                        FROM piloto p

                        LEFT JOIN fechas_pg f
                            ON p.fecha =
                               CAST(f.fecha AS DATE)

                        LEFT JOIN aerolineas_pg a
                            ON TRIM(p.codigo_aerolinea)
                               = a.codigo_aerolinea

                        LEFT JOIN aeropuertos_pg o
                            ON p.origin_bts_airport_id
                               = o.bts_airport_id

                        LEFT JOIN aeropuertos_pg d
                            ON p.dest_bts_airport_id
                               = d.bts_airport_id

                        LEFT JOIN archivos_pg ar
                            ON p.archivo_origen =
                               ar.archivo_origen
                    """)

                    total_base, sin_claves = db.execute("""
                        SELECT
                            COUNT(*),

                            COUNT(*) FILTER (
                                WHERE fecha_id IS NULL
                                   OR airline_id IS NULL
                                   OR origin_airport_id IS NULL
                                   OR destination_airport_id IS NULL
                                   OR archivo_origen_id IS NULL
                            )

                        FROM base
                    """).fetchone()

                    assert total_base == esperados
                    assert sin_claves == 0

                    print(
                        "Claves foráneas resueltas:",
                        f"{total_base:,}"
                    )


                    # ==========================================
                    # 10. VALIDAR HORARIOS PROGRAMADOS UTC
                    # ==========================================

                    db.execute("""
                        CREATE TEMP TABLE horarios AS

                        SELECT
                            *,

                            COALESCE(

                                DATE_DIFF(
                                    'minute',
                                    crs_dep_utc,
                                    crs_arr_utc
                                ) BETWEEN 1 AND 1440

                                AND CAST(
                                    timezone(
                                        origin_zona_horaria,
                                        timezone(
                                            'UTC',
                                            crs_dep_utc
                                        )
                                    ) AS DATE
                                ) = fecha

                                AND CAST(
                                    timezone(
                                        origin_zona_horaria,
                                        timezone(
                                            'UTC',
                                            crs_dep_utc
                                        )
                                    ) AS TIME
                                ) = crs_dep_time

                                AND CAST(
                                    timezone(
                                        dest_zona_horaria,
                                        timezone(
                                            'UTC',
                                            crs_arr_utc
                                        )
                                    ) AS TIME
                                ) = crs_arr_time,

                                FALSE

                            ) AS programado_ok

                        FROM base
                    """)


                    # ==========================================
                    # 11. TRATAMIENTO DE HORARIOS UTC REALES
                    # ==========================================

                    db.execute("""
                        CREATE TEMP TABLE ajustes_utc AS

                        WITH candidatos AS (

                            SELECT
                                h.*,
                                v.dias,

                                dep_utc +
                                v.dias * INTERVAL '1 day'
                                    AS dep_corregido,

                                arr_utc +
                                v.dias * INTERVAL '1 day'
                                    AS arr_corregido

                            FROM horarios h

                            CROSS JOIN (
                                VALUES
                                    (-2), (-1), (0), (1), (2)
                            ) AS v(dias)

                            WHERE cancelled = 0
                              AND diverted = 0
                              AND programado_ok

                              AND isfinite(dep_delay_minutes)
                              AND isfinite(arr_delay_minutes)
                              AND isfinite(actual_elapsed_time)

                              AND dep_delay_minutes >= 0
                              AND arr_delay_minutes >= 0
                              AND actual_elapsed_time > 0
                        ),

                        diferencias AS (

                            SELECT
                                *,

                                DATE_DIFF(
                                    'minute',
                                    crs_dep_utc,
                                    dep_corregido
                                ) AS dif_salida,

                                DATE_DIFF(
                                    'minute',
                                    crs_arr_utc,
                                    arr_corregido
                                ) AS dif_llegada,

                                DATE_DIFF(
                                    'minute',
                                    dep_corregido,
                                    arr_corregido
                                ) AS duracion

                            FROM candidatos
                        )

                        SELECT
                            rid,
                            dias,
                            dep_corregido,
                            arr_corregido

                        FROM diferencias

                        WHERE dif_salida > -720
                          AND dif_llegada > -720

                          AND ABS(
                              GREATEST(dif_salida, 0)
                              - dep_delay_minutes
                          ) <= 1

                          AND ABS(
                              GREATEST(dif_llegada, 0)
                              - arr_delay_minutes
                          ) <= 1

                          AND duracion > 0

                          AND ABS(
                              duracion - actual_elapsed_time
                          ) <= 1

                          AND CAST(
                              timezone(
                                  origin_zona_horaria,
                                  timezone(
                                      'UTC',
                                      dep_corregido
                                  )
                              ) AS TIME
                          ) = dep_time

                          AND CAST(
                              timezone(
                                  dest_zona_horaria,
                                  timezone(
                                      'UTC',
                                      arr_corregido
                                  )
                              ) AS TIME
                          ) = arr_time

                        QUALIFY COUNT(*) OVER (
                            PARTITION BY rid
                        ) = 1
                    """)


                    # ==========================================
                    # 12. CONSTRUIR DATASET OPTIMIZADO
                    # ==========================================

                    proyeccion = []

                    for c in COLUMNAS_FACT:

                        if c in COLUMNAS_SMALLINT:

                            proyeccion.append(
                                f"CAST(h.{c} AS SMALLINT) AS {c}"
                            )

                        elif c == "crs_dep_utc":

                            proyeccion.append("""
                                CASE
                                    WHEN h.programado_ok
                                    THEN h.crs_dep_utc
                                END AS crs_dep_utc
                            """)

                        elif c == "crs_arr_utc":

                            proyeccion.append("""
                                CASE
                                    WHEN h.programado_ok
                                    THEN h.crs_arr_utc
                                END AS crs_arr_utc
                            """)

                        elif c == "dep_utc":

                            proyeccion.append(
                                "a.dep_corregido AS dep_utc"
                            )

                        elif c == "arr_utc":

                            proyeccion.append(
                                "a.arr_corregido AS arr_utc"
                            )

                        else:

                            proyeccion.append(f"h.{c}")

                    columnas_select = ", ".join(
                        proyeccion
                    )

                    db.execute(f"""
                        CREATE TEMP TABLE carga AS

                        SELECT
                            {columnas_select},

                            CASE
                                WHEN h.cancelled = 1
                                  OR h.diverted = 1
                                    THEN 'no_evaluado'

                                WHEN NOT h.programado_ok
                                    THEN 'programado_inconsistente'

                                WHEN a.rid IS NULL
                                    THEN 'sin_ajuste_compatible'

                                WHEN a.dias = 0
                                    THEN 'sin_ajuste'

                                ELSE 'ajustado'
                            END AS control_utc

                        FROM horarios h

                        LEFT JOIN ajustes_utc a
                            ON h.rid = a.rid
                    """)

                    assert db.execute("""
                        SELECT COUNT(*) FROM carga
                    """).fetchone()[0] == esperados

                    resumen_utc = db.execute("""
                        SELECT
                            control_utc,
                            COUNT(*) AS registros
                        FROM carga
                        GROUP BY control_utc
                        ORDER BY registros DESC
                    """).df()

                    mostrar(
                        "TRATAMIENTO UTC",
                        resumen_utc
                    )


                    # ==========================================
                    # 13. CONTROL DE CALIDAD FINAL
                    # ==========================================

                    calidad = db.execute("""
                        SELECT

                            COUNT(*) AS total,

                            COUNT(*) FILTER (
                                WHERE crs_dep_utc IS NULL
                                   OR crs_arr_utc IS NULL
                            ) AS programados_utc_incompletos,

                            COUNT(*) FILTER (
                                WHERE estado_vuelo = 'valido'
                                  AND (
                                      dep_utc IS NULL
                                      OR arr_utc IS NULL
                                  )
                            ) AS operados_sin_utc_real,

                            COUNT(*) FILTER (
                                WHERE arr_utc < dep_utc
                            ) AS duraciones_negativas,

                            COUNT(*) FILTER (
                                WHERE ABS(
                                    DATE_DIFF(
                                        'minute',
                                        dep_utc,
                                        arr_utc
                                    ) - actual_elapsed_time
                                ) > 1
                            ) AS inconsistencias_duracion

                        FROM carga
                    """).df()

                    mostrar(
                        "VALIDACIÓN PREVIA",
                        calidad
                    )

                    assert (
                        calidad["duraciones_negativas"]
                        .iloc[0] == 0
                    )

                    assert (
                        calidad["inconsistencias_duracion"]
                        .iloc[0] == 0
                    )

                    metricas_invalidas = db.execute("""
                        SELECT COUNT(*)
                        FROM carga
                        WHERE distance IS NULL
                           OR distance <= 0
                           OR dep_delay_minutes < 0
                           OR arr_delay_minutes < 0
                           OR (
                               estado_vuelo = 'valido'
                               AND arr_delay_minutes IS NULL
                           )
                           OR (
                               arr_delay_minutes IS NOT NULL
                               AND arr_del15 IS DISTINCT FROM
                                   CASE
                                       WHEN arr_delay_minutes >= 15
                                       THEN 1 ELSE 0
                                   END
                           )
                    """).fetchone()[0]

                    assert metricas_invalidas == 0


                    # ==========================================
                    # 14. CARGA MASIVA OPTIMIZADA
                    # ==========================================

                    columnas_sql = ", ".join(
                        COLUMNAS_FACT
                    )

                    with TemporaryDirectory() as tmp:

                        csv_path = (
                            Path(tmp) / f"{periodo}.csv"
                        )

                        db.execute(rf"""
                            COPY (
                                SELECT {columnas_sql}
                                FROM carga
                            )
                            TO '{csv_path}'

                            (
                                FORMAT CSV,
                                HEADER TRUE,
                                NULLSTR '\N'
                            )
                        """)

                        csv_mib = (
                            csv_path.stat().st_size
                            / 1024**2
                        )

                        print(
                            "CSV temporal:",
                            round(csv_mib, 2),
                            "MiB"
                        )

                        comando_copy = rf"""
                            COPY dw.fact_flights (
                                {columnas_sql}
                            )

                            FROM STDIN

                            WITH (
                                FORMAT CSV,
                                HEADER TRUE,
                                NULL '\N',
                                ENCODING 'UTF8'
                            )
                        """

                        print("Iniciando COPY...")

                        with csv_path.open("rb") as f:

                            with cur.copy(
                                comando_copy
                            ) as copy:

                                while bloque := f.read(
                                    4 * 1024**2
                                ):

                                    copy.write(bloque)

                        print("COPY finalizado")


                    # ==========================================
                    # 15. CONCILIAR REGISTROS
                    # ==========================================

                    cur.execute("""
                        SELECT COUNT(*)
                        FROM dw.fact_flights
                        WHERE fecha_id BETWEEN %s AND %s
                    """, (
                        fecha_inicio,
                        fecha_fin
                    ))

                    cargados = cur.fetchone()[0]

                    assert cargados == esperados

                    estados_origen = dict(
                        db.execute("""
                            SELECT
                                estado_vuelo,
                                COUNT(*)
                            FROM piloto
                            GROUP BY estado_vuelo
                        """).fetchall()
                    )

                    cur.execute("""
                        SELECT
                            estado_vuelo,
                            COUNT(*)

                        FROM dw.fact_flights

                        WHERE fecha_id BETWEEN %s AND %s

                        GROUP BY estado_vuelo
                    """, (
                        fecha_inicio,
                        fecha_fin
                    ))

                    estados_destino = dict(
                        cur.fetchall()
                    )

                    assert (
                        estados_origen == estados_destino
                    )

                    segundos = round(
                        perf_counter() - inicio,
                        2
                    )


                    # ==========================================
                    # 16. REGISTRAR AUDITORÍA
                    # ==========================================

                    metadata = {
                        "fuentes": fuentes,

                        "version_modelo":
                            "optimizado_v1",

                        "version_tratamiento_utc":
                            "piloto_v1",

                        "control_utc": {
                            str(k): int(v)
                            for k, v in
                            resumen_utc.itertuples(
                                index=False,
                                name=None
                            )
                        },

                        "calidad": {
                            k: int(v)
                            for k, v in
                            calidad.iloc[0].items()
                        },

                        "estados": estados_destino,

                        "duplicados_origen": 0,

                        "csv_mib": round(csv_mib, 2)
                    }

                    cur.execute("""
                        INSERT INTO audit.etl_batches (
                            anio,
                            mes,
                            registros_esperados,
                            registros_cargados,
                            segundos,
                            metadata
                        )

                        VALUES (%s, %s, %s, %s, %s, %s)
                    """, (
                        anio,
                        mes,
                        esperados,
                        cargados,
                        segundos,
                        Jsonb(metadata)
                    ))

            # COMMIT exitoso al salir del bloque.

            print(
                f"\nPERÍODO {periodo}: CONFIRMADO"
            )

            print(f"Registros: {cargados:,}")
            print(f"Tiempo: {segundos} segundos")

            return {
                "periodo": periodo,
                "registros": cargados,
                "segundos": segundos,
                "registros_por_segundo": round(
                    cargados / max(segundos, 0.01),
                    2
                ),
                "estado": "Completado"
            }

        finally:

            db.close()


    # ==========================================================
    # 17. EJECUTAR LOS MESES PENDIENTES
    # ==========================================================

    resultados = []

    for fila in pendientes.head(
        MAX_MESES
    ).itertuples(index=False):

        try:

            resultado = cargar_mes(
                fila.anio,
                fila.mes,
                fila.esperados
            )

            resultados.append(resultado)

        except Exception as e:

            print("\nERROR EN EL PIPELINE")
            print("Tipo:", type(e).__name__)
            print("Detalle:", str(e))

            print(
                "Proceso detenido. Verifica la auditoría "
                "antes de reintentar."
            )

            break

    if resultados:

        mostrar(
            "RESULTADOS DE LA EJECUCIÓN",
            pd.DataFrame(resultados)
        )


    # ==========================================================
    # 18. RESUMEN GENERAL DE AUDITORÍA
    # ==========================================================

    resumen = consultar_pg("""
        SELECT

            COUNT(*) AS meses_cargados,

            COALESCE(
                SUM(registros_cargados), 0
            ) AS vuelos_cargados,

            67837175 -
            COALESCE(
                SUM(registros_cargados), 0
            ) AS vuelos_pendientes,

            ROUND(
                100.0 *
                COALESCE(
                    SUM(registros_cargados), 0
                ) / 67837175,
                4
            ) AS porcentaje_avance,

            ROUND(
                (
                    COALESCE(SUM(segundos), 0)
                )::NUMERIC,
                2
            ) AS segundos_acumulados

        FROM audit.etl_batches
    """)

    mostrar(
        "PROGRESO HISTÓRICO",
        resumen
    )


    # ==========================================================
    # 19. ALMACENAMIENTO REAL
    # ==========================================================

    almacenamiento = consultar_pg("""
        SELECT

            pg_size_pretty(
                pg_relation_size('dw.fact_flights')
            ) AS datos,

            pg_size_pretty(
                pg_indexes_size('dw.fact_flights')
            ) AS indices,

            pg_size_pretty(
                pg_total_relation_size('dw.fact_flights')
            ) AS total_fact,

            pg_size_pretty(
                pg_database_size(current_database())
            ) AS total_base_datos,

            pg_size_pretty(
                (
                    SELECT COALESCE(SUM(size), 0)::BIGINT
                    FROM pg_ls_waldir()
                )
            ) AS wal_actual
    """)

    mostrar(
        "ALMACENAMIENTO ACTUAL",
        almacenamiento
    )

    print("\n" + "=" * 90)
    print("EJECUCIÓN DEL PIPELINE FINALIZADA")
    print("=" * 90)


if __name__ == "__main__":
    main()
