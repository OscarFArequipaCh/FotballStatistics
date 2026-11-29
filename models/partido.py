from database.conexion import obtener_conexion
import pandas as pd


class Partido:
    @staticmethod
    def crear(liga_id, local_id, visitante_id, fecha,
              goles_local, goles_visitante,
              corners_local, corners_visitante,
              tarjetas_local, tarjetas_visitante,
              faltas_local, faltas_visitante,
              gx_local, gx_visitante):
        conn = obtener_conexion()
        conn.execute(
            """INSERT INTO partidos
               (liga_id, local_id, visitante_id, fecha,
                goles_local, goles_visitante,
                corners_local, corners_visitante,
                tarjetas_local, tarjetas_visitante,
                faltas_local, faltas_visitante,
                gx_local, gx_visitante)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (liga_id, local_id, visitante_id, fecha,
             goles_local, goles_visitante,
             corners_local, corners_visitante,
             tarjetas_local, tarjetas_visitante,
             faltas_local, faltas_visitante,
             gx_local, gx_visitante),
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
                   faltas_local, faltas_visitante,
                   gx_local, gx_visitante):
        conn = obtener_conexion()
        conn.execute(
            """UPDATE partidos SET
               liga_id=?, local_id=?, visitante_id=?, fecha=?,
               goles_local=?, goles_visitante=?,
               corners_local=?, corners_visitante=?,
               tarjetas_local=?, tarjetas_visitante=?,
               faltas_local=?, faltas_visitante=?,
               gx_local=?, gx_visitante=?
               WHERE id=?""",
            (liga_id, local_id, visitante_id, fecha,
             goles_local, goles_visitante,
             corners_local, corners_visitante,
             tarjetas_local, tarjetas_visitante,
             faltas_local, faltas_visitante,
             gx_local, gx_visitante,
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

    @staticmethod
    def leer_excel(ruta):
        COLUMNAS = [
            "Liga", "Local", "Visitante", "Fecha",
            "Goles Local", "Goles Visitante",
            "Corners Local", "Corners Visitante",
            "Tarjetas Local", "Tarjetas Visitante",
            "Faltas Local", "Faltas Visitante",
            "GX Local", "GX Visitante",
        ]

        try:
            df = pd.read_excel(ruta, dtype=str)
        except Exception as e:
            return {"filas": [{"nro": 0, "valido": False, "errores": [f"No se pudo leer el archivo: {e}"]}]}

        col_map = {}
        for c in df.columns:
            col_map[c.strip().lower()] = c

        missing = [c for c in COLUMNAS if c.lower() not in col_map]
        if missing:
            return {"filas": [{"nro": 0, "valido": False, "errores": [f"Columnas faltantes: {', '.join(missing)}"]}]}

        def val(v):
            if pd.isna(v) or str(v).strip() == "":
                return ""
            return str(v).strip()

        conn = obtener_conexion()
        rows = conn.execute(
            """SELECT l.nombre AS liga, eq_local.nombre AS local,
                      eq_vis.nombre AS visitante, p.fecha
               FROM partidos p
               JOIN ligas l ON p.liga_id = l.id
               JOIN equipos eq_local ON p.local_id = eq_local.id
               JOIN equipos eq_vis ON p.visitante_id = eq_vis.id"""
        ).fetchall()
        conn.close()
        existentes = {
            (r["liga"].lower(), r["local"].lower(), r["visitante"].lower(), r["fecha"])
            for r in rows
        }

        vistos = set()
        filas = []
        for idx, row in df.iterrows():
            nro = idx + 2
            errores = []

            liga = val(row[col_map["liga"]])
            local = val(row[col_map["local"]])
            visitante = val(row[col_map["visitante"]])
            fecha_raw = val(row[col_map["fecha"]])

            goles_local = val(row[col_map["goles local"]])
            goles_visitante = val(row[col_map["goles visitante"]])
            corners_local = val(row[col_map["corners local"]])
            corners_visitante = val(row[col_map["corners visitante"]])
            tarjetas_local = val(row[col_map["tarjetas local"]])
            tarjetas_visitante = val(row[col_map["tarjetas visitante"]])
            faltas_local = val(row[col_map["faltas local"]])
            faltas_visitante = val(row[col_map["faltas visitante"]])
            gx_local = val(row[col_map["gx local"]])
            gx_visitante = val(row[col_map["gx visitante"]])

            if not liga:
                errores.append("Liga: vacío")
            if not local:
                errores.append("Local: vacío")
            if not visitante:
                errores.append("Visitante: vacío")
            if local and visitante and local.lower() == visitante.lower():
                errores.append("Local y Visitante son el mismo equipo")

            fecha = ""
            if fecha_raw:
                try:
                    dt = pd.to_datetime(fecha_raw, errors="coerce")
                    if pd.isna(dt):
                        errores.append(f"Fecha: inválida '{fecha_raw}'")
                    else:
                        fecha = dt.strftime("%Y-%m-%d")
                except Exception:
                    errores.append(f"Fecha: inválida '{fecha_raw}'")
            else:
                errores.append("Fecha: vacía")

            if fecha:
                clave = (liga.lower(), local.lower(), visitante.lower(), fecha)
                if clave in existentes:
                    errores.append("Duplicado: ya existe en la BD")
                elif clave in vistos:
                    errores.append("Duplicado: repetido en el archivo")
                vistos.add(clave)

            campos_int = [
                ("Goles Local", goles_local),
                ("Goles Visitante", goles_visitante),
                ("Corners Local", corners_local),
                ("Corners Visitante", corners_visitante),
                ("Tarjetas Local", tarjetas_local),
                ("Tarjetas Visitante", tarjetas_visitante),
                ("Faltas Local", faltas_local),
                ("Faltas Visitante", faltas_visitante),
            ]
            nums = {}
            for name, raw in campos_int:
                key = name.lower().replace(" ", "_")
                if raw == "":
                    nums[key] = 0
                else:
                    try:
                        v = int(float(raw))
                        if v < 0:
                            errores.append(f"{name}: negativo ({raw})")
                            nums[key] = 0
                        else:
                            nums[key] = v
                    except ValueError:
                        errores.append(f"{name}: no es número ('{raw}')")
                        nums[key] = 0

            campos_float = [
                ("GX Local", gx_local),
                ("GX Visitante", gx_visitante),
            ]
            for name, raw in campos_float:
                key = name.lower().replace(" ", "_")
                if raw == "":
                    nums[key] = 0.0
                else:
                    try:
                        v = round(float(raw), 2)
                        if v < 0:
                            errores.append(f"{name}: negativo ({raw})")
                            nums[key] = 0.0
                        else:
                            nums[key] = v
                    except ValueError:
                        errores.append(f"{name}: no es número ('{raw}')")
                        nums[key] = 0.0

            filas.append({
                "nro": nro,
                "liga": liga,
                "local": local,
                "visitante": visitante,
                "fecha": fecha,
                **nums,
                "valido": len(errores) == 0,
                "errores": errores,
            })

        return {"filas": filas}

    @staticmethod
    def importar_filas(filas_validas):
        conn = obtener_conexion()
        importados = 0
        errores = []
        try:
            conn.execute("BEGIN")
            for f in filas_validas:
                try:
                    row = conn.execute(
                        "SELECT id FROM ligas WHERE nombre = ?", (f["liga"],)
                    ).fetchone()
                    if row:
                        liga_id = row["id"]
                    else:
                        cursor = conn.execute(
                            "INSERT INTO ligas (nombre, pais) VALUES (?, ?)",
                            (f["liga"], ""),
                        )
                        liga_id = cursor.lastrowid

                    row = conn.execute(
                        "SELECT id FROM equipos WHERE nombre = ? AND liga_id = ?",
                        (f["local"], liga_id),
                    ).fetchone()
                    if row:
                        local_id = row["id"]
                    else:
                        cursor = conn.execute(
                            "INSERT INTO equipos (nombre, liga_id) VALUES (?, ?)",
                            (f["local"], liga_id),
                        )
                        local_id = cursor.lastrowid

                    row = conn.execute(
                        "SELECT id FROM equipos WHERE nombre = ? AND liga_id = ?",
                        (f["visitante"], liga_id),
                    ).fetchone()
                    if row:
                        visitante_id = row["id"]
                    else:
                        cursor = conn.execute(
                            "INSERT INTO equipos (nombre, liga_id) VALUES (?, ?)",
                            (f["visitante"], liga_id),
                        )
                        visitante_id = cursor.lastrowid

                    existe = conn.execute(
                        "SELECT 1 FROM partidos WHERE liga_id = ? AND local_id = ? AND visitante_id = ? AND fecha = ?",
                        (liga_id, local_id, visitante_id, f["fecha"]),
                    ).fetchone()
                    if existe:
                        errores.append({"fila": f["nro"], "mensaje": "duplicado en la BD"})
                        continue

                    conn.execute(
                        """INSERT INTO partidos
                           (liga_id, local_id, visitante_id, fecha,
                            goles_local, goles_visitante,
                            corners_local, corners_visitante,
                            tarjetas_local, tarjetas_visitante,
                            faltas_local, faltas_visitante,
                            gx_local, gx_visitante)
                           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                        (liga_id, local_id, visitante_id, f["fecha"],
                         f["goles_local"], f["goles_visitante"],
                         f["corners_local"], f["corners_visitante"],
                         f["tarjetas_local"], f["tarjetas_visitante"],
                         f["faltas_local"], f["faltas_visitante"],
                         f["gx_local"], f["gx_visitante"]),
                    )
                    importados += 1
                except Exception as e:
                    errores.append({"fila": f["nro"], "mensaje": str(e)})
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise
        finally:
            conn.close()
        return importados, errores
