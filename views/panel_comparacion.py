from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox,
    QFrame, QProgressBar, QSizePolicy, QScrollArea,
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from controllers.estadisticas import Estadisticas
from models.liga import Liga
from models.equipo import Equipo


class _CardCounter(QFrame):
    def __init__(self, label_text, parent=None):
        super().__init__(parent)
        self.setMinimumWidth(50)
        self.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #ddd;
                border-radius: 6px;
            }
        """)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(2, 2, 2, 2)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(0)

        self.valor = QLabel("0")
        self.valor.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.valor.setStyleSheet("font-size: 16px; font-weight: bold; color: #0f3460;")
        layout.addWidget(self.valor)

        self.desc = QLabel(label_text)
        self.desc.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.desc.setStyleSheet("font-size: 10px; color: #666;")
        layout.addWidget(self.desc)

    def set_valor(self, v):
        self.valor.setText(str(v))


class _TeamCard(QFrame):
    def __init__(self, rol_label, border_color, metric_plural, parent=None):
        super().__init__(parent)
        self.setStyleSheet(f"""
            QFrame {{
                background-color: white;
                border: 2px solid {border_color};
                border-radius: 12px;
                padding: 10px;
            }}
        """)
        layout = QVBoxLayout(self)
        layout.setSpacing(8)

        bars_layout = QHBoxLayout()
        bars_layout.setSpacing(10)

        self.bar1 = _StatBar(f"{metric_plural} de {rol_label}", "#ef4444")
        self.bar2 = _StatBar(f"Total {metric_plural}", "#3b82f6")

        bars_layout.addWidget(self.bar1)
        bars_layout.addWidget(self.bar2)
        layout.addLayout(bars_layout)

        counters_layout = QHBoxLayout()
        counters_layout.setSpacing(4)
        counters_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.c_gano = _CardCounter("Ganó")
        self.c_empato = _CardCounter("Empató")
        self.c_perdio = _CardCounter("Perdió")

        counters_layout.addWidget(self.c_gano)
        counters_layout.addWidget(self.c_empato)
        counters_layout.addWidget(self.c_perdio)
        layout.addLayout(counters_layout)

    def actualizar(self, data):
        self.bar1.set_valor(data["rol"], data["prom_rol"], data["pct_rol"])
        self.bar2.set_valor(data["total"], data["prom_total"], data["pct_total"])

        self.c_gano.set_valor(data["gano"])
        self.c_empato.set_valor(data["empato"])
        self.c_perdio.set_valor(data["perdio"])

    def limpiar(self, rol_label):
        self.bar1.limpiar()
        self.bar2.limpiar()
        self.c_gano.set_valor(0)
        self.c_empato.set_valor(0)
        self.c_perdio.set_valor(0)


class _KpiBox(QFrame):
    def __init__(self, label, color, parent=None):
        super().__init__(parent)
        self.setMinimumWidth(100)
        self.setStyleSheet(f"""
            QFrame {{
                background-color: {color};
                border-radius: 12px;
                padding: 12px;
            }}
        """)
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(4)

        self.lbl = QLabel(label)
        self.lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl.setStyleSheet("font-size: 13px; color: rgba(255,255,255,0.9); font-weight: bold;")
        layout.addWidget(self.lbl)

        self.valor = QLabel("0.0")
        self.valor.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.valor.setStyleSheet("font-size: 36px; font-weight: bold; color: #fff;")
        layout.addWidget(self.valor)

    def set_valor(self, v):
        self.valor.setText(str(v))


class _PredictionPanel(QFrame):
    def __init__(self, metric_plural, parent=None):
        super().__init__(parent)
        self.setStyleSheet("""
            QFrame {
                background-color: #f8f9fc;
                border: 1px solid #d0d5e0;
                border-radius: 14px;
                padding: 16px;
            }
        """)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 14, 20, 14)
        layout.setSpacing(12)

        title = QLabel(f"⚡ Predicción de {metric_plural}")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        f = QFont()
        f.setPointSize(16)
        f.setBold(True)
        title.setFont(f)
        title.setStyleSheet("color: #0f3460; border: none;")
        layout.addWidget(title)

        # KPI row
        kpi_row = QHBoxLayout()
        kpi_row.setSpacing(18)

        self.kpi_local = _KpiBox("Esperado Local", "#3b82f6")
        self.kpi_vis = _KpiBox("Esperado Visitante", "#f59e0b")
        self.kpi_total = _KpiBox("Total Esperado", "#0f3460")

        kpi_row.addWidget(self.kpi_local)
        kpi_row.addWidget(self.kpi_vis)
        kpi_row.addWidget(self.kpi_total)
        layout.addLayout(kpi_row)

        # Over/Under row
        ou_row = QHBoxLayout()
        ou_row.setSpacing(12)

        self.over_bar = _ProbBar("Over", "#22c55e")
        self.under_bar = _ProbBar("Under", "#ef4444")

        ou_row.addWidget(self.over_bar)
        ou_row.addWidget(self.under_bar)
        layout.addLayout(ou_row)

        # Team with most stat row
        self.team_bar = _TeamProbBar()
        layout.addWidget(self.team_bar)

    def actualizar(self, data, local_nombre, visit_nombre):
        self.kpi_local.set_valor(data["e_local"])
        self.kpi_vis.set_valor(data["e_vis"])
        self.kpi_total.set_valor(data["total"])

        self.over_bar.actualizar(data["prob_over"], data["threshold"])
        self.under_bar.actualizar(data["prob_under"], data["threshold"])

        self.team_bar.actualizar(
            local_nombre, data["prob_local_more"],
            data["prob_draw"],
            visit_nombre, data["prob_vis_more"],
        )

    def limpiar(self):
        self.kpi_local.set_valor("--")
        self.kpi_vis.set_valor("--")
        self.kpi_total.set_valor("--")
        self.over_bar.limpiar()
        self.under_bar.limpiar()
        self.team_bar.limpiar()


class _ProbBar(QFrame):
    def __init__(self, label, color, parent=None):
        super().__init__(parent)
        self._color = color
        self._is_over = label == "Over"
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)

        header = QHBoxLayout()
        self.lbl = QLabel(f"{label} ")
        self.lbl.setStyleSheet(f"font-size: 14px; color: {color}; font-weight: bold; border: none;")
        header.addWidget(self.lbl)
        header.addStretch()
        self.pct = QLabel("0%")
        self.pct.setStyleSheet("font-size: 14px; color: #555; font-weight: bold; border: none;")
        header.addWidget(self.pct)
        layout.addLayout(header)

        self.bar = QProgressBar()
        self.bar.setRange(0, 100)
        self.bar.setValue(0)
        self.bar.setTextVisible(False)
        self.bar.setFixedHeight(20)
        self.bar.setStyleSheet(f"""
            QProgressBar {{
                background-color: #e0e0e0;
                border-radius: 10px;
                border: none;
            }}
            QProgressBar::chunk {{
                background-color: {color};
                border-radius: 10px;
            }}
        """)
        layout.addWidget(self.bar)

    def actualizar(self, prob, threshold):
        prefix = "Over" if self._is_over else "Under"
        self.lbl.setText(f"{prefix} {threshold}")
        self.pct.setText(f"{prob}%")
        self.bar.setValue(int(prob))

    def limpiar(self):
        self.lbl.setText("--")
        self.pct.setText("0%")
        self.bar.setValue(0)


class _TeamProbBar(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 4, 0, 4)
        layout.setSpacing(6)

        self.lbl = QLabel("Seleccione equipos para ver predicción")
        self.lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl.setStyleSheet("font-size: 13px; color: #888; font-weight: bold; border: none;")
        layout.addWidget(self.lbl)

        self.bar = QProgressBar()
        self.bar.setRange(0, 100)
        self.bar.setValue(0)
        self.bar.setTextVisible(True)
        self.bar.setFixedHeight(26)
        self.bar.setStyleSheet("""
            QProgressBar {
                background-color: #e0e0e0;
                border-radius: 13px;
                border: none;
                text-align: center;
                font-size: 12px;
                font-weight: bold;
                color: #fff;
            }
            QProgressBar::chunk {
                background-color: #3b82f6;
                border-radius: 13px;
            }
        """)
        layout.addWidget(self.bar)

    def actualizar(self, local_nombre, prob_local, prob_draw, visit_nombre, prob_vis):
        total = prob_local + prob_draw + prob_vis
        if total == 0:
            self.limpiar()
            return
        self.lbl.setText(f"🏆 {local_nombre}: {prob_local}%  |  Empate: {prob_draw}%  |  {visit_nombre}: {prob_vis}%")

        p_local = prob_local
        p_draw = prob_draw
        p_vis = prob_vis

        # Build a segmented bar representation using a single progress bar
        # Show the most likely team's color
        if p_local >= p_vis and p_local >= p_draw:
            color = "#3b82f6"
            bar_val = p_local
        elif p_vis >= p_local and p_vis >= p_draw:
            color = "#f59e0b"
            bar_val = p_vis
        else:
            color = "#8b5cf6"
            bar_val = p_draw

        self.bar.setValue(int(bar_val))
        self.bar.setStyleSheet(f"""
            QProgressBar {{
                background-color: #e0e0e0;
                border-radius: 13px;
                border: none;
                text-align: center;
                font-size: 12px;
                font-weight: bold;
                color: #fff;
            }}
            QProgressBar::chunk {{
                background-color: {color};
                border-radius: 13px;
            }}
        """)
        self.bar.setFormat(f"{(local_nombre + ' ' if p_local >= p_draw and p_local >= p_vis else visit_nombre + ' ' if p_vis >= p_local and p_vis >= p_draw else 'Empate ')}{bar_val:.0f}%")

    def limpiar(self):
        self.lbl.setText("Seleccione equipos para ver predicción")
        self.bar.setValue(0)
        self.bar.setFormat("")


class _DistribucionTable(QFrame):
    def __init__(self, equipo_label, rol, parent=None):
        super().__init__(parent)
        self._rol = rol  # "local" or "visitante"
        self.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #d0d5e0;
                border-radius: 10px;
                padding: 10px;
            }
        """)
        layout = QVBoxLayout(self)
        layout.setSpacing(4)

        header = QLabel(equipo_label)
        header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header.setStyleSheet("font-size: 14px; font-weight: bold; color: #0f3460; border: none;")
        layout.addWidget(header)

        sep = QFrame()
        sep.setFixedHeight(1)
        sep.setStyleSheet("background-color: #e0e0e0; border: none;")
        layout.addWidget(sep)

        self.rows = []
        for k_display in [0, 1, 2, 3, "4+"]:
            row = QHBoxLayout()
            row.setSpacing(6)

            lbl_k = QLabel(str(k_display))
            lbl_k.setFixedWidth(25)
            lbl_k.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lbl_k.setStyleSheet("font-size: 12px; font-weight: bold; color: #333; border: none;")

            lbl_p = QLabel("--%")
            lbl_p.setFixedWidth(42)
            lbl_p.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lbl_p.setStyleSheet("font-size: 12px; color: #555; border: none;")

            bar = QProgressBar()
            bar.setRange(0, 100)
            bar.setValue(0)
            bar.setTextVisible(False)
            bar.setFixedHeight(14)
            bar.setFixedWidth(100)
            bar.setStyleSheet("""
                QProgressBar {
                    background-color: #e0e0e0;
                    border-radius: 8px;
                    border: none;
                }
                QProgressBar::chunk {
                    background-color: #3b82f6;
                    border-radius: 8px;
                }
            """)

            row.addWidget(lbl_k)
            row.addWidget(lbl_p)
            row.addWidget(bar)
            layout.addLayout(row)
            self.rows.append((lbl_k, lbl_p, bar))

    def actualizar(self, distribucion_list):
        prob_key = "prob_local" if self._rol == "local" else "prob_vis"
        for i, k_display in enumerate([0, 1, 2, 3, "4+"]):
            _, lbl_p, bar = self.rows[i]
            if k_display == "4+":
                prob = sum(d[prob_key] for d in distribucion_list if d["k"] >= 4)
            else:
                match = [d for d in distribucion_list if d["k"] == k_display]
                prob = match[0][prob_key] if match else 0
            lbl_p.setText(f"{prob:.1f}%")
            bar.setValue(int(prob))

    def limpiar(self):
        for _, lbl_p, bar in self.rows:
            lbl_p.setText("--%")
            bar.setValue(0)


class _StatBar(QFrame):
    def __init__(self, titulo, color, parent=None):
        super().__init__(parent)
        self._color = color
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(4)

        self.label = QLabel(titulo)
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.label.setStyleSheet("font-size: 11px; color: #555; font-weight: bold;")
        layout.addWidget(self.label)

        self.valor = QLabel("0")
        self.valor.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.valor.setStyleSheet("font-size: 30px; font-weight: bold; color: #0f3460;")
        layout.addWidget(self.valor)

        self.bar = QProgressBar()
        self.bar.setRange(0, 100)
        self.bar.setValue(0)
        self.bar.setTextVisible(False)
        self.bar.setFixedHeight(18)
        self.bar.setStyleSheet(f"""
            QProgressBar {{
                background-color: #e0e0e0;
                border-radius: 12px;
                border: none;
            }}
            QProgressBar::chunk {{
                background-color: {color};
                border-radius: 12px;
            }}
        """)
        layout.addWidget(self.bar)

        self.prom = QLabel("Promedio: 0.0")
        self.prom.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.prom.setStyleSheet("font-size: 12px; color: #999;")
        layout.addWidget(self.prom)

    def set_valor(self, val, promedio, pct):
        self.valor.setText(str(val))
        self.bar.setValue(min(pct, 100))
        self.prom.setText(f"Promedio: {promedio}")

    def limpiar(self):
        self.valor.setText("0")
        self.bar.setValue(0)
        self.prom.setText("Promedio: 0.0")


class PanelComparacion(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 25, 30, 25)
        layout.setSpacing(0)

        header = QLabel("⚑ Comparación de Equipos")
        header.setStyleSheet("font-size: 24px; font-weight: bold;")
        layout.addWidget(header)

        subtitle = QLabel("Selecciona una liga y dos equipos para ver predicciones y comparar estadísticas de goles, córners, tarjetas, faltas y GX.")
        subtitle.setStyleSheet("font-size: 14px; color: #000; margin-bottom: 10px;")
        layout.addWidget(subtitle)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setStyleSheet("background: transparent;")
        layout.addWidget(scroll)

        scroll_content = QWidget()
        scroll_layout = QVBoxLayout(scroll_content)
        scroll_layout.setContentsMargins(0, 0, 0, 0)
        scroll_layout.setSpacing(20)

        selectors = QHBoxLayout()
        selectors.setSpacing(25)

        self.combo_liga = QComboBox()
        self.combo_liga.setMinimumWidth(200)
        self.combo_liga.setStyleSheet("padding: 8px 12px; color: #000; font-size: 14px;")
        selectors.addWidget(_field_widget("Liga", self.combo_liga))

        self.combo_visitante = QComboBox()
        self.combo_visitante.setMinimumWidth(200)
        self.combo_visitante.setStyleSheet("padding: 8px 12px; color: #000; font-size: 14px;")
        selectors.addWidget(_field_widget("Equipo Visitante", self.combo_visitante))

        self.combo_local = QComboBox()
        self.combo_local.setMinimumWidth(200)
        self.combo_local.setStyleSheet("padding: 8px 12px; color: #000; font-size: 14px;")
        selectors.addWidget(_field_widget("Equipo Local", self.combo_local))

        selectors.addStretch()
        scroll_layout.addLayout(selectors)

        team_row = QHBoxLayout()
        team_row.setSpacing(20)
        self.lbl_local_name = QLabel("Local: --")
        self.lbl_local_name.setStyleSheet("font-size: 16px; font-weight: bold; color: #16a34a; border: none;")
        self.lbl_visitante_name = QLabel("Visitante: --")
        self.lbl_visitante_name.setStyleSheet("font-size: 16px; font-weight: bold; color: #2563eb; border: none;")
        team_row.addWidget(self.lbl_local_name)
        team_row.addStretch()
        team_row.addWidget(self.lbl_visitante_name)
        scroll_layout.addLayout(team_row)

        self.lbl_vacio = QLabel("Seleccione los equipos para ver la comparación")
        self.lbl_vacio.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_vacio.setStyleSheet("font-size: 16px; color: #999; padding: 40px;")
        scroll_layout.addWidget(self.lbl_vacio)

        self._cards = []
        self._metric_sections = {}
        self._prediction_panels = {}
        self._metric_labels = {}

        # --- Goles section (at top) ---
        goles_title = QLabel("⚽ Predicción de Goles")
        goles_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        fg = QFont()
        fg.setPointSize(20)
        fg.setBold(True)
        goles_title.setFont(fg)
        goles_title.setStyleSheet("color: #0f3460; margin: 10px 0;")
        scroll_layout.addWidget(goles_title)

        self.pred_goles = _PredictionPanel("Gol")
        self._prediction_panels["goles"] = self.pred_goles
        scroll_layout.addWidget(self.pred_goles)

        self.lbl_both_none = QLabel("Ambos Anotan: --%  |  Nadie Anota: --%")
        self.lbl_both_none.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_both_none.setStyleSheet("font-size: 14px; color: #555; padding: 6px; border: none;")
        scroll_layout.addWidget(self.lbl_both_none)

        dist_row = QHBoxLayout()
        dist_row.setSpacing(20)

        self.dist_local = _DistribucionTable("Local", "local")
        self.dist_visitante = _DistribucionTable("Visitante", "visitante")

        dist_row.addWidget(self.dist_local)
        dist_row.addWidget(self.dist_visitante)
        scroll_layout.addLayout(dist_row)

        self.lbl_most_likely = QLabel("Marcador más probable: --")
        self.lbl_most_likely.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_most_likely.setStyleSheet("font-size: 13px; color: #888; font-style: italic; border: none;")
        scroll_layout.addWidget(self.lbl_most_likely)

        # --- Other metric sections ---
        for metric_key, metric_plural, icon in [
            ("corners", "Córners", "⚑"),
            ("tarjetas", "Tarjetas", "🟨"),
            ("faltas", "Faltas", "⚠"),
            ("gx", "GX", "🎯"),
        ]:
            section_title = QLabel(f"{icon} Estadísticas de {metric_plural}")
            section_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
            f = QFont()
            f.setPointSize(20)
            f.setBold(True)
            section_title.setFont(f)
            section_title.setStyleSheet("color: #0f3460; margin: 10px 0;")
            scroll_layout.addWidget(section_title)

            cards = QHBoxLayout()
            cards.setSpacing(20)

            card_local = _TeamCard("Local", "#16a34a", metric_plural)
            card_visitante = _TeamCard("Visitante", "#2563eb", metric_plural)

            cards.addWidget(card_local)
            cards.addWidget(card_visitante)
            scroll_layout.addLayout(cards)

            self._metric_sections[metric_key] = (card_local, card_visitante)
            self._cards.extend([card_local, card_visitante])

            pred = _PredictionPanel(metric_plural)
            self._prediction_panels[metric_key] = pred
            self._metric_labels[metric_key] = metric_plural
            scroll_layout.addWidget(pred)

        footer = QFrame()
        footer.setStyleSheet("""
            QFrame {
                background-color: #f0f0f0;
                border-radius: 10px;
                padding: 15px;
            }
        """)
        footer_layout = QVBoxLayout(footer)
        footer_label = QLabel(
            "Los resultados (G/E/P) corresponden a la cantidad de partidos en los que el "
            "equipo obtuvo más, igual o menos córners, tarjetas, faltas o GX que su rival "
            "según su rol (local o visitante).\n\n"
            "La predicción usa el modelo: E = (promedio propio + promedio concedido rival) / 2 "
            "con distribución Poisson."
        )
        footer_label.setWordWrap(True)
        footer_label.setStyleSheet("color: #777; font-size: 13px;")
        footer_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        footer_layout.addWidget(footer_label)
        scroll_layout.addWidget(footer)

        scroll_layout.addStretch()
        scroll.setWidget(scroll_content)

        self.combo_liga.currentIndexChanged.connect(self._on_liga_change)
        self.combo_visitante.currentIndexChanged.connect(self._actualizar)
        self.combo_local.currentIndexChanged.connect(self._actualizar)

        self._cargar_ligas()

    def _cargar_ligas(self):
        self.combo_liga.clear()
        self.combo_liga.addItem("Seleccionar Liga", None)
        for liga in Liga.listar():
            self.combo_liga.addItem(liga["nombre"], liga["id"])

    def _on_liga_change(self):
        liga_id = self.combo_liga.currentData()
        self.combo_visitante.clear()
        self.combo_local.clear()
        self.combo_visitante.addItem("Seleccionar Equipo", None)
        self.combo_local.addItem("Seleccionar Equipo", None)
        if liga_id is not None:
            for eq in Equipo.listar_por_liga(liga_id):
                self.combo_visitante.addItem(eq["nombre"], eq["id"])
                self.combo_local.addItem(eq["nombre"], eq["id"])
        self._limpiar_tarjetas()

    def _limpiar_tarjetas(self):
        for card_local, card_visitante in self._metric_sections.values():
            card_local.limpiar("Local")
            card_visitante.limpiar("Visitante")
        for pred in self._prediction_panels.values():
            pred.limpiar()
        self.dist_local.limpiar()
        self.dist_visitante.limpiar()
        self.lbl_local_name.setText("Local: --")
        self.lbl_visitante_name.setText("Visitante: --")
        self.lbl_both_none.setText("Ambos Anotan: --%  |  Nadie Anota: --%")
        self.lbl_most_likely.setText("Marcador más probable: --")
        self.lbl_vacio.show()

    def _actualizar(self):
        vid = self.combo_visitante.currentData()
        lid = self.combo_local.currentData()
        liga_id = self.combo_liga.currentData()

        if vid is None or lid is None or vid == lid:
            self._limpiar_tarjetas()
            if vid is not None and lid is not None and vid == lid:
                self.lbl_vacio.setText("Los equipos deben ser distintos")
                self.lbl_vacio.show()
            return

        self.lbl_vacio.hide()

        data = Estadisticas.comparar_equipos(lid, vid, liga_id)
        if data is None:
            self.lbl_vacio.setText("No hay datos para estos equipos")
            self.lbl_vacio.show()
            return

        self.lbl_local_name.setText(f"Local: {data['local']['nombre']}")
        self.lbl_visitante_name.setText(f"Visitante: {data['visitante']['nombre']}")

        for metric_key, (card_local, card_visitante) in self._metric_sections.items():
            card_local.actualizar(data["local"][metric_key])
            card_visitante.actualizar(data["visitante"][metric_key])

        pred = Estadisticas.predecir_enfrentamiento(lid, vid, liga_id)
        if pred:
            for metric_key, panel in self._prediction_panels.items():
                panel.actualizar(
                    pred[metric_key],
                    pred["local"]["nombre"],
                    pred["visitante"]["nombre"],
                )

            g = pred["goles"]
            self.lbl_both_none.setText(
                f"Ambos Anotan: {g['prob_both_score']}%  |  Nadie Anota: {g['prob_none_score']}%"
            )
            self.dist_local.actualizar(g["distribucion"])
            self.dist_visitante.actualizar(g["distribucion"])
            ml = g["most_likely_score"]
            self.lbl_most_likely.setText(
                f"Marcador más probable: {ml['local']}-{ml['visitante']} ({ml['prob']}%)"
            )


def _field_widget(label_text, combo):
    w = QWidget()
    layout = QVBoxLayout(w)
    layout.setContentsMargins(0, 0, 0, 0)
    layout.setSpacing(5)
    lbl = QLabel(label_text)
    lbl.setStyleSheet("font-weight: bold; font-size: 13px; color: #555;")
    layout.addWidget(lbl)
    layout.addWidget(combo)
    return w
