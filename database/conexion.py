import sqlite3
import os
import sys

_DATA_DIR = os.path.join(
    os.environ.get("APPDATA", os.path.join(os.path.expanduser("~"), ".local", "share")),
    "FootballStatistics",
)
os.makedirs(_DATA_DIR, exist_ok=True)
DB_PATH = os.path.join(_DATA_DIR, "football_stats.db")


def obtener_conexion():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def _columna_existe(conn, tabla, columna):
    cursor = conn.execute(f"PRAGMA table_info({tabla})")
    return any(row["name"] == columna for row in cursor.fetchall())


def migrar_db():
    conn = obtener_conexion()

    if _columna_existe(conn, "partidos", "amarillas_local"):
        conn.execute("PRAGMA foreign_keys = OFF")
        conn.execute("BEGIN TRANSACTION")

        conn.execute("""
            CREATE TABLE partidos_nuevo (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                liga_id INTEGER NOT NULL,
                local_id INTEGER NOT NULL,
                visitante_id INTEGER NOT NULL,
                fecha TEXT NOT NULL,
                goles_local INTEGER NOT NULL DEFAULT 0,
                goles_visitante INTEGER NOT NULL DEFAULT 0,
                corners_local INTEGER NOT NULL DEFAULT 0,
                corners_visitante INTEGER NOT NULL DEFAULT 0,
                tarjetas_local INTEGER NOT NULL DEFAULT 0,
                tarjetas_visitante INTEGER NOT NULL DEFAULT 0,
                faltas_local INTEGER NOT NULL DEFAULT 0,
                faltas_visitante INTEGER NOT NULL DEFAULT 0,
                gx_local REAL NOT NULL DEFAULT 0,
                gx_visitante REAL NOT NULL DEFAULT 0,
                FOREIGN KEY (liga_id) REFERENCES ligas(id) ON DELETE CASCADE,
                FOREIGN KEY (local_id) REFERENCES equipos(id) ON DELETE CASCADE,
                FOREIGN KEY (visitante_id) REFERENCES equipos(id) ON DELETE CASCADE
            )
        """)

        conn.execute("""
            INSERT INTO partidos_nuevo (
                id, liga_id, local_id, visitante_id, fecha,
                goles_local, goles_visitante,
                corners_local, corners_visitante,
                tarjetas_local, tarjetas_visitante,
                faltas_local, faltas_visitante
            )
            SELECT
                id, liga_id, local_id, visitante_id, fecha,
                goles_local, goles_visitante,
                corners_local, corners_visitante,
                amarillas_local + rojas_local,
                amarillas_visitante + rojas_visitante,
                faltas_local, faltas_visitante
            FROM partidos
        """)

        conn.execute("DROP TABLE partidos")
        conn.execute("ALTER TABLE partidos_nuevo RENAME TO partidos")
        conn.execute("PRAGMA foreign_keys = ON")
        conn.commit()

    if not _columna_existe(conn, "partidos", "gx_local"):
        conn.execute("ALTER TABLE partidos ADD COLUMN gx_local REAL NOT NULL DEFAULT 0")
        conn.execute("ALTER TABLE partidos ADD COLUMN gx_visitante REAL NOT NULL DEFAULT 0")
        conn.commit()

    conn.close()


def inicializar_db():
    if getattr(sys, "frozen", False):
        base = os.path.join(sys._MEIPASS, "database")
    else:
        base = os.path.dirname(__file__)
    script_path = os.path.join(base, "esquema.sql")
    with open(script_path, encoding="utf-8") as f:
        schema = f.read()
    conn = obtener_conexion()
    conn.executescript(schema)
    conn.close()
    migrar_db()
