from database.conexion import obtener_conexion
from collections import defaultdict


class Estadisticas:
    def __init__(self, equipo_id=None, liga_id=None):
        self.equipo_id = equipo_id
        self.liga_id = liga_id
        self._datos = None

    def _cargar_partidos(self):
        conn = obtener_conexion()
        query = """
            SELECT p.*, l.nombre AS liga_nombre,
                   e_local.nombre AS local_nombre,
                   e_vis.nombre AS visitante_nombre
            FROM partidos p
            JOIN ligas l ON p.liga_id = l.id
            JOIN equipos e_local ON p.local_id = e_local.id
            JOIN equipos e_vis ON p.visitante_id = e_vis.id
            WHERE 1=1
        """
        params = []
        if self.liga_id:
            query += " AND p.liga_id = ?"
            params.append(self.liga_id)
        if self.equipo_id:
            query += " AND (p.local_id = ? OR p.visitante_id = ?)"
            params.extend([self.equipo_id, self.equipo_id])
        query += " ORDER BY p.fecha"
        rows = conn.execute(query, params).fetchall()
        conn.close()
        self._datos = rows

    def _partidos_filtrados(self):
        if self._datos is None:
            self._cargar_partidos()
        return self._datos

    def resumen_global(self):
        partidos = self._partidos_filtrados()
        total = len(partidos)
        if total == 0:
            return {}

        goles_local = sum(p["goles_local"] for p in partidos)
        goles_visitante = sum(p["goles_visitante"] for p in partidos)
        corners_local = sum(p["corners_local"] for p in partidos)
        corners_visitante = sum(p["corners_visitante"] for p in partidos)
        tarjetas_local = sum(p["tarjetas_local"] for p in partidos)
        tarjetas_visitante = sum(p["tarjetas_visitante"] for p in partidos)
        faltas_local = sum(p["faltas_local"] for p in partidos)
        faltas_visitante = sum(p["faltas_visitante"] for p in partidos)

        return {
            "total_partidos": total,
            "prom_goles_local": round(goles_local / total, 2),
            "prom_goles_visitante": round(goles_visitante / total, 2),
            "prom_goles_partido": round((goles_local + goles_visitante) / total, 2),
            "prom_corners_local": round(corners_local / total, 2),
            "prom_corners_visitante": round(corners_visitante / total, 2),
            "prom_corners_partido": round((corners_local + corners_visitante) / total, 2),
            "prom_tarjetas_local": round(tarjetas_local / total, 2),
            "prom_tarjetas_visitante": round(tarjetas_visitante / total, 2),
            "prom_tarjetas_partido": round((tarjetas_local + tarjetas_visitante) / total, 2),
            "prom_faltas_local": round(faltas_local / total, 2),
            "prom_faltas_visitante": round(faltas_visitante / total, 2),
            "prom_faltas_partido": round((faltas_local + faltas_visitante) / total, 2),
        }

    def estadisticas_por_equipo(self):
        partidos = self._partidos_filtrados()
        stats = defaultdict(lambda: {
            "pj": 0, "pg": 0, "pe": 0, "pp": 0,
            "gf": 0, "gc": 0,
            "corners": 0, "tarjetas": 0, "faltas": 0,
            "puntos": 0,
            "pj_local": 0, "pj_visita": 0,
            "pg_local": 0, "pg_visita": 0,
        })

        for p in partidos:
            for equipo_id, es_local in [(p["local_id"], True), (p["visitante_id"], False)]:
                s = stats[equipo_id]
                s["pj"] += 1
                if es_local:
                    s["pj_local"] += 1
                else:
                    s["pj_visita"] += 1

            goles_local = p["goles_local"]
            goles_vis = p["goles_visitante"]

            stats[p["local_id"]]["gf"] += goles_local
            stats[p["local_id"]]["gc"] += goles_vis
            stats[p["visitante_id"]]["gf"] += goles_vis
            stats[p["visitante_id"]]["gc"] += goles_local

            stats[p["local_id"]]["corners"] += p["corners_local"]
            stats[p["visitante_id"]]["corners"] += p["corners_visitante"]
            stats[p["local_id"]]["tarjetas"] += p["tarjetas_local"]
            stats[p["visitante_id"]]["tarjetas"] += p["tarjetas_visitante"]
            stats[p["local_id"]]["faltas"] += p["faltas_local"]
            stats[p["visitante_id"]]["faltas"] += p["faltas_visitante"]

            if goles_local > goles_vis:
                stats[p["local_id"]]["pg"] += 1
                stats[p["local_id"]]["puntos"] += 3
                stats[p["local_id"]]["pg_local"] += 1
                stats[p["visitante_id"]]["pp"] += 1
            elif goles_local < goles_vis:
                stats[p["visitante_id"]]["pg"] += 1
                stats[p["visitante_id"]]["puntos"] += 3
                stats[p["visitante_id"]]["pg_visita"] += 1
                stats[p["local_id"]]["pp"] += 1
            else:
                stats[p["local_id"]]["pe"] += 1
                stats[p["local_id"]]["puntos"] += 1
                stats[p["visitante_id"]]["pe"] += 1
                stats[p["visitante_id"]]["puntos"] += 1

        conn = obtener_conexion()
        resultados = []
        for eid, s in stats.items():
            row = conn.execute(
                "SELECT nombre FROM equipos WHERE id = ?", (eid,)
            ).fetchone()
            if row is None:
                continue
            nombre = row["nombre"]
            pj = s["pj"]
            resultados.append({
                "equipo_id": eid,
                "equipo": nombre,
                "pj": pj,
                "pg": s["pg"],
                "pe": s["pe"],
                "pp": s["pp"],
                "gf": s["gf"],
                "gc": s["gc"],
                "dg": s["gf"] - s["gc"],
                "puntos": s["puntos"],
                "prom_puntos": round(s["puntos"] / pj, 2) if pj else 0,
                "prom_gf": round(s["gf"] / pj, 2) if pj else 0,
                "prom_gc": round(s["gc"] / pj, 2) if pj else 0,
                "prom_corners": round(s["corners"] / pj, 2) if pj else 0,
                "prom_tarjetas": round(s["tarjetas"] / pj, 2) if pj else 0,
                "prom_faltas": round(s["faltas"] / pj, 2) if pj else 0,
                "porc_victorias": round(s["pg"] / pj * 100, 1) if pj else 0,
                "pj_local": s["pj_local"],
                "pj_visita": s["pj_visita"],
                "pg_local": s["pg_local"],
                "pg_visita": s["pg_visita"],
            })
        conn.close()
        return sorted(resultados, key=lambda x: x["puntos"], reverse=True)

    @staticmethod
    def comparar_equipos(equipo_local_id, equipo_visitante_id, liga_id=None):
        conn = obtener_conexion()

        eq_local = conn.execute(
            "SELECT nombre FROM equipos WHERE id = ?", (equipo_local_id,)
        ).fetchone()
        eq_visitante = conn.execute(
            "SELECT nombre FROM equipos WHERE id = ?", (equipo_visitante_id,)
        ).fetchone()

        if not eq_local or not eq_visitante:
            conn.close()
            return None

        local_name = eq_local["nombre"]
        visitante_name = eq_visitante["nombre"]

        # --- General stats for each team (all matches in league) ---
        def _stats_equipo(eid, rol_local):
            q_total = """
                SELECT SUM(CASE WHEN local_id = ? THEN corners_local ELSE corners_visitante END) AS c,
                       COUNT(*) AS total
                FROM partidos
                WHERE local_id = ? OR visitante_id = ?
            """
            params_total = [eid, eid, eid]
            if liga_id:
                q_total += " AND liga_id = ?"
                params_total.append(liga_id)
            row = conn.execute(q_total, params_total).fetchone()
            total = row["total"] or 0
            corners_total = row["c"] or 0

            if rol_local:
                q_rol = """
                    SELECT SUM(corners_local) AS c, COUNT(*) AS pj
                    FROM partidos WHERE local_id = ?
                """
                params_rol = [eid]
            else:
                q_rol = """
                    SELECT SUM(corners_visitante) AS c, COUNT(*) AS pj
                    FROM partidos WHERE visitante_id = ?
                """
                params_rol = [eid]

            if liga_id:
                q_rol += " AND liga_id = ?"
                params_rol.append(liga_id)

            row_rol = conn.execute(q_rol, params_rol).fetchone()
            corners_rol = row_rol["c"] or 0
            pj_rol = row_rol["pj"] or 0

            return {
                "corners_rol": corners_rol,
                "prom_rol": round(corners_rol / pj_rol, 2) if pj_rol else 0,
                "pj_rol": pj_rol,
                "corners_total": corners_total,
                "prom_total": round(corners_total / total, 2) if total else 0,
                "pj_total": total,
            }

        local_stats = _stats_equipo(equipo_local_id, True)
        visitante_stats = _stats_equipo(equipo_visitante_id, False)

        # --- G/E/P counters by role ---
        def _contar_rol(rol_query, params_rol, corners_mios, corners_rival):
            rows = conn.execute(rol_query, params_rol).fetchall()
            g = e = p = 0
            for r in rows:
                if r[corners_mios] > r[corners_rival]:
                    g += 1
                elif r[corners_mios] < r[corners_rival]:
                    p += 1
                else:
                    e += 1
            return g, e, p

        q_local = "SELECT corners_local, corners_visitante FROM partidos WHERE local_id = ?"
        params_local = [equipo_local_id]
        if liga_id:
            q_local += " AND liga_id = ?"
            params_local.append(liga_id)
        local_gano, local_empato, local_perdio = _contar_rol(
            q_local, params_local, "corners_local", "corners_visitante"
        )

        q_vis = "SELECT corners_visitante, corners_local FROM partidos WHERE visitante_id = ?"
        params_vis = [equipo_visitante_id]
        if liga_id:
            q_vis += " AND liga_id = ?"
            params_vis.append(liga_id)
        visitante_gano, visitante_empato, visitante_perdio = _contar_rol(
            q_vis, params_vis, "corners_visitante", "corners_local"
        )

        conn.close()

        max_valor = max(
            local_stats["corners_rol"], local_stats["corners_total"],
            visitante_stats["corners_rol"], visitante_stats["corners_total"], 1
        )

        def pct(val):
            return int(val / max_valor * 100)

        return {
            "local": {
                "nombre": local_name,
                **local_stats,
                "pct_rol": pct(local_stats["corners_rol"]),
                "pct_total": pct(local_stats["corners_total"]),
                "gano": local_gano,
                "empato": local_empato,
                "perdio": local_perdio,
            },
            "visitante": {
                "nombre": visitante_name,
                **visitante_stats,
                "pct_rol": pct(visitante_stats["corners_rol"]),
                "pct_total": pct(visitante_stats["corners_total"]),
                "gano": visitante_gano,
                "empato": visitante_empato,
                "perdio": visitante_perdio,
            },
        }

    def datos_para_grafico(self, tipo, limite=10):
        equipos_stats = self.estadisticas_por_equipo()
        if not equipos_stats:
            return [], []

        ordenados = sorted(
            equipos_stats, key=lambda x: x[tipo], reverse=True
        )[:limite]

        nombres = [e["equipo"] for e in ordenados]
        valores = [e[tipo] for e in ordenados]
        return nombres, valores
