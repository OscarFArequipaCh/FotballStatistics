from database.conexion import obtener_conexion


class Partido:
    @staticmethod
    def crear(liga_id, local_id, visitante_id, fecha,
              goles_local, goles_visitante,
              corners_local, corners_visitante,
              tarjetas_local, tarjetas_visitante,
              faltas_local, faltas_visitante):
        conn = obtener_conexion()
        conn.execute(
            """INSERT INTO partidos
               (liga_id, local_id, visitante_id, fecha,
                goles_local, goles_visitante,
                corners_local, corners_visitante,
                tarjetas_local, tarjetas_visitante,
                faltas_local, faltas_visitante)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (liga_id, local_id, visitante_id, fecha,
             goles_local, goles_visitante,
             corners_local, corners_visitante,
             tarjetas_local, tarjetas_visitante,
             faltas_local, faltas_visitante),
        )
        conn.commit()
        conn.close()

    @staticmethod
    def listar():
        conn = obtener_conexion()
        rows = conn.execute(
            """SELECT p.*, l.nombre AS liga_nombre,
                      eq_local.nombre AS local_nombre,
                      eq_vis.nombre AS visitante_nombre
               FROM partidos p
               JOIN ligas l ON p.liga_id = l.id
               JOIN equipos eq_local ON p.local_id = eq_local.id
               JOIN equipos eq_vis ON p.visitante_id = eq_vis.id
               ORDER BY p.fecha DESC"""
        ).fetchall()
        conn.close()
        return rows

    @staticmethod
    def obtener(id):
        conn = obtener_conexion()
        row = conn.execute(
            """SELECT p.*, l.nombre AS liga_nombre,
                      eq_local.nombre AS local_nombre,
                      eq_vis.nombre AS visitante_nombre
               FROM partidos p
               JOIN ligas l ON p.liga_id = l.id
               JOIN equipos eq_local ON p.local_id = eq_local.id
               JOIN equipos eq_vis ON p.visitante_id = eq_vis.id
               WHERE p.id = ?""",
            (id,),
        ).fetchone()
        conn.close()
        return row

    @staticmethod
    def actualizar(id, liga_id, local_id, visitante_id, fecha,
                   goles_local, goles_visitante,
                   corners_local, corners_visitante,
                   tarjetas_local, tarjetas_visitante,
                   faltas_local, faltas_visitante):
        conn = obtener_conexion()
        conn.execute(
            """UPDATE partidos SET
               liga_id=?, local_id=?, visitante_id=?, fecha=?,
               goles_local=?, goles_visitante=?,
               corners_local=?, corners_visitante=?,
               tarjetas_local=?, tarjetas_visitante=?,
               faltas_local=?, faltas_visitante=?
               WHERE id=?""",
            (liga_id, local_id, visitante_id, fecha,
             goles_local, goles_visitante,
             corners_local, corners_visitante,
             tarjetas_local, tarjetas_visitante,
             faltas_local, faltas_visitante,
             id),
        )
        conn.commit()
        conn.close()

    @staticmethod
    def eliminar(id):
        conn = obtener_conexion()
        conn.execute("DELETE FROM partidos WHERE id = ?", (id,))
        conn.commit()
        conn.close()
