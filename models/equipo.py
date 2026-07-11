from database.conexion import obtener_conexion


class Equipo:
    @staticmethod
    def crear(nombre, liga_id):
        conn = obtener_conexion()
        conn.execute(
            "INSERT INTO equipos (nombre, liga_id) VALUES (?, ?)",
            (nombre, liga_id),
        )
        conn.commit()
        conn.close()

    @staticmethod
    def listar():
        conn = obtener_conexion()
        rows = conn.execute(
            """SELECT e.*, l.nombre AS liga_nombre
               FROM equipos e JOIN ligas l ON e.liga_id = l.id
               ORDER BY e.nombre"""
        ).fetchall()
        conn.close()
        return rows

    @staticmethod
    def listar_por_liga(liga_id):
        conn = obtener_conexion()
        rows = conn.execute(
            "SELECT * FROM equipos WHERE liga_id = ? ORDER BY nombre", (liga_id,)
        ).fetchall()
        conn.close()
        return rows

    @staticmethod
    def obtener(id):
        conn = obtener_conexion()
        row = conn.execute("SELECT * FROM equipos WHERE id = ?", (id,)).fetchone()
        conn.close()
        return row

    @staticmethod
    def actualizar(id, nombre, liga_id):
        conn = obtener_conexion()
        conn.execute(
            "UPDATE equipos SET nombre = ?, liga_id = ? WHERE id = ?",
            (nombre, liga_id, id),
        )
        conn.commit()
        conn.close()

    @staticmethod
    def eliminar(id):
        conn = obtener_conexion()
        conn.execute("DELETE FROM equipos WHERE id = ?", (id,))
        conn.commit()
        conn.close()
