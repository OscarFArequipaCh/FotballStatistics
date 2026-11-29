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
        gx_local = sum(p["gx_local"] for p in partidos)
        gx_visitante = sum(p["gx_visitante"] for p in partidos)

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
            "prom_gx_local": round(gx_local / total, 2),
            "prom_gx_visitante": round(gx_visitante / total, 2),
            "prom_gx_partido": round((gx_local + gx_visitante) / total, 2),
        }

    def estadisticas_por_equipo(self):
        partidos = self._partidos_filtrados()
        stats = defaultdict(lambda: {
            "pj": 0, "pg": 0, "pe": 0, "pp": 0,
            "gf": 0, "gc": 0,
            "corners": 0, "tarjetas": 0, "faltas": 0, "gx": 0.0,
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
            stats[p["local_id"]]["gx"] += p["gx_local"]
            stats[p["visitante_id"]]["gx"] += p["gx_visitante"]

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
                "prom_gx": round(s["gx"] / pj, 2) if pj else 0,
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

        METRICAS = [
            ("corners", "corners_local", "corners_visitante"),
            ("tarjetas", "tarjetas_local", "tarjetas_visitante"),
            ("faltas", "faltas_local", "faltas_visitante"),
            ("gx", "gx_local", "gx_visitante"),
        ]

        # --- General stats for each team (all matches in league) ---
        def _stats_equipo(eid, rol_local):
            cols_total = ", ".join(
                f"SUM(CASE WHEN local_id = ? THEN {c_local} ELSE {c_vis} END) AS {key}"
                for key, c_local, c_vis in METRICAS
            )
            q_total = f"""
                SELECT {cols_total}, COUNT(*) AS total
                FROM partidos
                WHERE local_id = ? OR visitante_id = ?
            """
            params_total = [eid] * len(METRICAS) + [eid, eid]
            if liga_id:
                q_total += " AND liga_id = ?"
                params_total.append(liga_id)
            row = conn.execute(q_total, params_total).fetchone()
            total = row["total"] or 0

            if rol_local:
                cols_rol = ", ".join(
                    f"SUM({c_local}) AS {key}" for key, c_local, _ in METRICAS
                )
                q_rol = f"""
                    SELECT {cols_rol}, COUNT(*) AS pj
                    FROM partidos WHERE local_id = ?
                """
                params_rol = [eid]
            else:
                cols_rol = ", ".join(
                    f"SUM({c_vis}) AS {key}" for key, _, c_vis in METRICAS
                )
                q_rol = f"""
                    SELECT {cols_rol}, COUNT(*) AS pj
                    FROM partidos WHERE visitante_id = ?
                """
                params_rol = [eid]

            if liga_id:
                q_rol += " AND liga_id = ?"
                params_rol.append(liga_id)

            row_rol = conn.execute(q_rol, params_rol).fetchone()
            pj_rol = row_rol["pj"] or 0

            result = {}
            for key, _, _ in METRICAS:
                rol_val = row_rol[key] or 0
                total_val = row[key] or 0
                result[key] = {
                    "rol": rol_val,
                    "prom_rol": round(rol_val / pj_rol, 2) if pj_rol else 0,
                    "pj_rol": pj_rol,
                    "total": total_val,
                    "prom_total": round(total_val / total, 2) if total else 0,
                    "pj_total": total,
                }
            return result

        local_stats = _stats_equipo(equipo_local_id, True)
        visitante_stats = _stats_equipo(equipo_visitante_id, False)

        # --- G/E/P counters by role for each metric ---
        def _contar_rol(q, params, col_mios, col_rival):
            rows = conn.execute(q, params).fetchall()
            g = e = p = 0
            for r in rows:
                if r[col_mios] > r[col_rival]:
                    g += 1
                elif r[col_mios] < r[col_rival]:
                    p += 1
                else:
                    e += 1
            return g, e, p

        for stats_dict, eid, rol_local in [
            (local_stats, equipo_local_id, True),
            (visitante_stats, equipo_visitante_id, False),
        ]:
            for key, col_mios, col_rival in METRICAS:
                if rol_local:
                    q = f"SELECT {col_mios}, {col_rival} FROM partidos WHERE local_id = ?"
                else:
                    q = f"SELECT {col_mios}, {col_rival} FROM partidos WHERE visitante_id = ?"
                params = [eid]
                if liga_id:
                    q += " AND liga_id = ?"
                    params.append(liga_id)
                g, e, p = _contar_rol(q, params, col_mios, col_rival)
                stats_dict[key].update({"gano": g, "empato": e, "perdio": p})

        conn.close()

        # --- Build result with pct per metric ---
        def _armar_team(nombre, stats):
            team = {"nombre": nombre}
            for key, _, _ in METRICAS:
                m = stats[key]
                max_v = max(m["rol"], m["total"], 1)
                def pct(v):
                    return int(v / max_v * 100)
                team[key] = {
                    **m,
                    "nombre": nombre,
                    "pct_rol": pct(m["rol"]),
                    "pct_total": pct(m["total"]),
                }
            return team

        return {
            "local": _armar_team(local_name, local_stats),
            "visitante": _armar_team(visitante_name, visitante_stats),
        }

    @staticmethod
    def predecir_enfrentamiento(equipo_local_id, equipo_visitante_id, liga_id=None):
        import math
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

        METRICAS = [
            ("corners", "corners_local", "corners_visitante"),
            ("tarjetas", "tarjetas_local", "tarjetas_visitante"),
            ("faltas", "faltas_local", "faltas_visitante"),
            ("gx", "gx_local", "gx_visitante"),
            ("goles", "goles_local", "goles_visitante"),
        ]
        THRESHOLDS = {"corners": 9.5, "tarjetas": 5.5, "faltas": 22.5, "gx": 2.5, "goles": 2.5}

        def get_avg(q, params):
            row = conn.execute(q, params).fetchone()
            return row[0] or 0

        result = {
            "local": {"nombre": eq_local["nombre"]},
            "visitante": {"nombre": eq_visitante["nombre"]},
        }

        for key, col_local, col_vis in METRICAS:
            lid, vid = equipo_local_id, equipo_visitante_id

            def _query(col, col2, eid, rol_col):
                q = f"SELECT AVG({col}) FROM partidos WHERE {rol_col} = ?"
                params = [eid]
                if liga_id:
                    q += " AND liga_id = ?"
                    params.append(liga_id)
                return get_avg(q, params)

            prom_of_local = _query(col_local, col_vis, lid, "local_id")
            prom_def_local = _query(col_vis, col_local, lid, "local_id")
            prom_of_vis = _query(col_vis, col_local, vid, "visitante_id")
            prom_def_vis = _query(col_local, col_vis, vid, "visitante_id")

            e_local = round((prom_of_local + prom_def_vis) / 2, 2)
            e_vis = round((prom_def_local + prom_of_vis) / 2, 2)
            total = round(e_local + e_vis, 2)

            threshold = THRESHOLDS[key]
            under_k = int(threshold)

            def poisson_pmf(k, lam):
                if lam <= 0:
                    return 1.0 if k == 0 else 0.0
                return math.exp(-lam) * (lam ** k) / math.factorial(k)

            prob_under = sum(poisson_pmf(i, total) for i in range(under_k + 1))
            prob_over = round((1 - prob_under) * 100, 1)
            prob_under = round(prob_under * 100, 1)

            max_k = max(int(e_local + 5 * math.sqrt(e_local + 1)),
                        int(e_vis + 5 * math.sqrt(e_vis + 1)), 10)
            pmf_local = [poisson_pmf(i, e_local) for i in range(max_k + 1)]
            pmf_vis = [poisson_pmf(i, e_vis) for i in range(max_k + 1)]

            prob_local_more = prob_draw = 0.0
            for i in range(max_k + 1):
                for j in range(max_k + 1):
                    p = pmf_local[i] * pmf_vis[j]
                    if i > j:
                        prob_local_more += p
                    elif i == j:
                        prob_draw += p
            prob_vis_more = round((1 - prob_local_more - prob_draw) * 100, 1)
            prob_local_more = round(prob_local_more * 100, 1)
            prob_draw = round(prob_draw * 100, 1)

            dist = [
                {
                    "k": k,
                    "prob_local": round(poisson_pmf(k, e_local) * 100, 1),
                    "prob_vis": round(poisson_pmf(k, e_vis) * 100, 1),
                    "prob_total": round(poisson_pmf(k, total) * 100, 1),
                }
                for k in range(min(max_k + 1, 16))
            ]

            result[key] = {
                "prom_of_local": round(prom_of_local, 2),
                "prom_def_local": round(prom_def_local, 2),
                "prom_of_vis": round(prom_of_vis, 2),
                "prom_def_vis": round(prom_def_vis, 2),
                "e_local": e_local,
                "e_vis": e_vis,
                "total": total,
                "threshold": threshold,
                "prob_over": prob_over,
                "prob_under": prob_under,
                "prob_local_more": prob_local_more,
                "prob_vis_more": prob_vis_more,
                "prob_draw": prob_draw,
                "distribucion": dist,
            }

            if key == "goles":
                pmf0_local = poisson_pmf(0, e_local)
                pmf0_vis = poisson_pmf(0, e_vis)
                result[key]["prob_both_score"] = round((1 - pmf0_local) * (1 - pmf0_vis) * 100, 1)
                result[key]["prob_none_score"] = round(pmf0_local * pmf0_vis * 100, 1)

                best = {"local": 0, "visitante": 0, "prob": 0}
                for i in range(8):
                    for j in range(8):
                        joint = poisson_pmf(i, e_local) * poisson_pmf(j, e_vis)
                        if joint > best["prob"]:
                            best = {"local": i, "visitante": j, "prob": joint}
                best["prob"] = round(best["prob"] * 100, 1)
                result[key]["most_likely_score"] = best

        conn.close()
        return result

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
