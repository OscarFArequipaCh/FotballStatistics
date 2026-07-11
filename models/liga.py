from database.conexion import obtener_conexion


class Liga:
    @staticmethod
    def crear(nombre, pais=""):
        conn = obtener_conexion()
        conn.execute("INSERT INTO ligas (nombre, pais) VALUES (?, ?)", (nombre, pais))
        conn.commit()
        conn.close()

    @staticmethod
    def listar():
        conn = obtener_conexion()
        rows = conn.execute("SELECT * FROM ligas ORDER BY nombre").fetchall()
        conn.close()
        return rows

    @staticmethod
    def obtener(id):
        conn = obtener_conexion()
        row = conn.execute("SELECT * FROM ligas WHERE id = ?", (id,)).fetchone()
        conn.close()
        return row

    @staticmethod
    def actualizar(id, nombre, pais):
        conn = obtener_conexion()
        conn.execute(
            "UPDATE ligas SET nombre = ?, pais = ? WHERE id = ?",
            (nombre, pais, id),
        )
        conn.commit()
        conn.close()

    @staticmethod
    def eliminar(id):
        conn = obtener_conexion()
        conn.execute("DELETE FROM ligas WHERE id = ?", (id,))
        conn.commit()
        conn.close()
