from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox, QFrame, QGridLayout, QHBoxLayout, QLabel, QProgressBar,
    QScrollArea, QSizePolicy, QTabWidget, QVBoxLayout, QWidget,
)

from controllers.estadisticas import Estadisticas
from models.equipo import Equipo
from models.liga import Liga


def _set_property(widget, name, value):
    widget.setProperty(name, value)
    widget.style().unpolish(widget)
    widget.style().polish(widget)


class _KpiCard(QFrame):
    def __init__(self, title, kind="total", parent=None):
        super().__init__(parent)
        self.setObjectName("KpiBox")
        _set_property(self, "kind", kind)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 8, 10, 8)
        layout.setSpacing(2)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.title = QLabel(title)
        self.title.setObjectName("KpiTitle")
        self.title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.title)

        self.value = QLabel("--")
        self.value.setObjectName("KpiValue")
        self.value.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.value)

        self.caption = QLabel("")
        self.caption.setObjectName("KpiCaption")
        self.caption.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.caption.hide()
        layout.addWidget(self.caption)

    def set_value(self, value, caption=None):
        self.value.setText(str(value))
        if caption is None:
            self.caption.hide()
            self.caption.setText("")
        else:
            self.caption.setText(str(caption))
            self.caption.show()


class _ProbBar(QFrame):
    def __init__(self, label, kind, parent=None):
        super().__init__(parent)
        self._kind = kind
        self._base_label = label

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)

        header = QHBoxLayout()
        self.lbl = QLabel(label)
        self.lbl.setObjectName("ProbLabel")
        _set_property(self.lbl, "kind", kind)
        header.addWidget(self.lbl)
        header.addStretch()
        self.pct = QLabel("--%")
        self.pct.setObjectName("ProbPct")
        header.addWidget(self.pct)
        layout.addLayout(header)

        self.bar = QProgressBar()
        self.bar.setObjectName("MetricBar")
        _set_property(self.bar, "kind", kind)
        self.bar.setRange(0, 100)
        self.bar.setValue(0)
        self.bar.setTextVisible(False)
        self.bar.setFixedHeight(16)
        layout.addWidget(self.bar)

    def set_value(self, value, suffix=""):
        label = self._base_label if not suffix else f"{self._base_label} {suffix}"
        self.lbl.setText(label)
        self.pct.setText(f"{value}%")
        self.bar.setValue(int(float(value)))

    def clear(self):
        self.lbl.setText(self._base_label)
        self.pct.setText("--%")
        self.bar.setValue(0)


class _InfoCard(QFrame):
    def __init__(self, title, kind="neutral", parent=None):
        super().__init__(parent)
        self.setObjectName("InfoCard")
        _set_property(self, "kind", kind)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 8, 10, 8)
        layout.setSpacing(2)

        self.title = QLabel(title)
        self.title.setObjectName("InfoTitle")
        self.title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.title)

        self.value = QLabel("--")
        self.value.setObjectName("InfoValue")
        self.value.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.value)

        self.caption = QLabel("")
        self.caption.setObjectName("InfoCaption")
        self.caption.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.caption.hide()
        layout.addWidget(self.caption)

    def set_value(self, value, caption=None):
        self.value.setText(str(value))
        if caption:
            self.caption.setText(str(caption))
            self.caption.show()
        else:
            self.caption.hide()
            self.caption.setText("")


class _SegmentedResultBar(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("SegmentedResultCard")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 8, 10, 8)
        layout.setSpacing(6)

        title = QLabel("Probabilidad de resultado")
        title.setObjectName("SectionSubtitle")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        labels = QHBoxLayout()
        labels.setSpacing(6)
        self.lbl_local = QLabel("Local: --%")
        self.lbl_local.setObjectName("ResultLabelLocal")
        self.lbl_local.setAlignment(Qt.AlignmentFlag.AlignLeft)
        self.lbl_draw = QLabel("Empate: --%")
        self.lbl_draw.setObjectName("ResultLabelDraw")
        self.lbl_draw.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_vis = QLabel("Visitante: --%")
        self.lbl_vis.setObjectName("ResultLabelVisitante")
        self.lbl_vis.setAlignment(Qt.AlignmentFlag.AlignRight)
        labels.addWidget(self.lbl_local, 1)
        labels.addWidget(self.lbl_draw, 1)
        labels.addWidget(self.lbl_vis, 1)
        layout.addLayout(labels)

        bar_row = QHBoxLayout()
        bar_row.setSpacing(2)
        self.seg_local = QFrame()
        self.seg_local.setObjectName("SegmentLocal")
        self.seg_local.setFixedHeight(18)
        self.seg_draw = QFrame()
        self.seg_draw.setObjectName("SegmentDraw")
        self.seg_draw.setFixedHeight(18)
        self.seg_vis = QFrame()
        self.seg_vis.setObjectName("SegmentVisitante")
        self.seg_vis.setFixedHeight(18)
        bar_row.addWidget(self.seg_local)
        bar_row.addWidget(self.seg_draw)
        bar_row.addWidget(self.seg_vis)
        self._bar_layout = bar_row
        layout.addLayout(bar_row)

        self.clear()

    def set_values(self, local_name, local_pct, draw_pct, vis_name, vis_pct):
        self.lbl_local.setText(f"{local_name}: {local_pct}%")
        self.lbl_draw.setText(f"Empate: {draw_pct}%")
        self.lbl_vis.setText(f"{vis_name}: {vis_pct}%")
        vals = [max(0.0, float(local_pct)), max(0.0, float(draw_pct)), max(0.0, float(vis_pct))]
        total = sum(vals) or 1.0
        weights = [max(1, int(round(v * 1000 / total))) for v in vals]
        self._bar_layout.setStretch(0, weights[0])
        self._bar_layout.setStretch(1, weights[1])
        self._bar_layout.setStretch(2, weights[2])

    def clear(self):
        self.lbl_local.setText("Local: --%")
        self.lbl_draw.setText("Empate: --%")
        self.lbl_vis.setText("Visitante: --%")
        self._bar_layout.setStretch(0, 1)
        self._bar_layout.setStretch(1, 1)
        self._bar_layout.setStretch(2, 1)

class _DistributionCard(QFrame):
    def __init__(self, title, role, parent=None):
        super().__init__(parent)
        self._role = role
        self.setObjectName("DistributionCard")
        _set_property(self, "role", role)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 8, 10, 8)
        layout.setSpacing(4)

        self.header = QLabel(title)
        self.header.setObjectName("DistHeader")
        self.header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.header)

        sep = QFrame()
        sep.setObjectName("Separator")
        sep.setFixedHeight(1)
        layout.addWidget(sep)

        self.rows = []
        for k_display in [0, 1, 2, 3, "4+"]:
            row = QHBoxLayout()
            row.setSpacing(6)
            lbl_k = QLabel(str(k_display))
            lbl_k.setObjectName("DistK")
            lbl_k.setFixedWidth(22)
            lbl_k.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lbl_p = QLabel("--%")
            lbl_p.setObjectName("DistP")
            lbl_p.setFixedWidth(42)
            lbl_p.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            bar = QProgressBar()
            bar.setObjectName("MetricBar")
            _set_property(bar, "kind", "visitante" if role == "visitante" else "accent")
            bar.setRange(0, 100)
            bar.setValue(0)
            bar.setTextVisible(False)
            bar.setFixedHeight(12)
            row.addWidget(lbl_k)
            row.addWidget(lbl_p)
            row.addWidget(bar, 1)
            layout.addLayout(row)
            self.rows.append((k_display, lbl_p, bar))

    def set_title(self, title):
        self.header.setText(title)

    def set_values(self, distribucion_list):
        prob_key = "prob_local" if self._role == "local" else "prob_vis"
        for i, (k_display, lbl_p, bar) in enumerate(self.rows):
            if k_display == "4+":
                prob = sum(d[prob_key] for d in distribucion_list if d["k"] >= 4)
            else:
                match = [d for d in distribucion_list if d["k"] == k_display]
                prob = match[0][prob_key] if match else 0
            lbl_p.setText(f"{prob:.1f}%")
            bar.setValue(int(round(prob)))

    def clear(self):
        for _, lbl_p, bar in self.rows:
            lbl_p.setText("--%")
            bar.setValue(0)


class _MetricHistoryCard(QFrame):
    def __init__(self, role_label, parent=None):
        super().__init__(parent)
        self.role = "local" if role_label == "Local" else "visitante"
        self.setObjectName("TeamCard")
        _set_property(self, "role", self.role)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 8, 10, 8)
        layout.setSpacing(4)

        self.title = QLabel(role_label)
        self.title.setObjectName("CardHeader")
        self.title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.title)

        self.name = QLabel("--")
        self.name.setObjectName("TeamNameLocal" if self.role == "local" else "TeamNameVisitante")
        self.name.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.name)

        grid = QGridLayout()
        grid.setHorizontalSpacing(8)
        grid.setVerticalSpacing(4)

        self.value_role = self._add_row(grid, 0, "Cantidad en rol")
        self.value_total = self._add_row(grid, 1, "Total registrado")
        self.value_prom_role = self._add_row(grid, 2, "Promedio en rol")
        self.value_prom_total = self._add_row(grid, 3, "Promedio total")
        layout.addLayout(grid)

    def _add_row(self, grid, row, label):
        lbl = QLabel(label)
        lbl.setObjectName("StatLabel")
        val = QLabel("--")
        val.setObjectName("StatValueCompact")
        val.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        grid.addWidget(lbl, row, 0)
        grid.addWidget(val, row, 1)
        return val

    def set_team_name(self, name):
        self.name.setText(name)

    def set_values(self, data):
        self.value_role.setText(str(data.get("rol", 0)))
        self.value_total.setText(str(data.get("total", 0)))
        self.value_prom_role.setText(str(data.get("prom_rol", 0)))
        self.value_prom_total.setText(str(data.get("prom_total", 0)))

    def clear(self):
        self.name.setText("--")
        for w in (self.value_role, self.value_total, self.value_prom_role, self.value_prom_total):
            w.setText("--")


class _ResultHistoryCard(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("Card")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 8, 10, 8)
        layout.setSpacing(4)

        title = QLabel("Historial de resultados")
        title.setObjectName("SectionSubtitle")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        grid = QGridLayout()
        grid.setHorizontalSpacing(10)
        grid.setVerticalSpacing(4)
        hdr_result = QLabel("Resultado")
        hdr_local = QLabel("Local")
        hdr_vis = QLabel("Visitante")
        for i, hdr in enumerate((hdr_result, hdr_local, hdr_vis)):
            hdr.setObjectName("TableHeaderCell")
            hdr.setAlignment(Qt.AlignmentFlag.AlignCenter if i else Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
            grid.addWidget(hdr, 0, i)

        self.cells = {}
        for row, (key, label, kind) in enumerate([
            ("gano", "Ganó", "success"),
            ("empato", "Empató", "draw"),
            ("perdio", "Perdió", "danger"),
        ], start=1):
            name = QLabel(label)
            name.setObjectName("ResultRowLabel")
            _set_property(name, "kind", kind)
            local = QLabel("--")
            local.setObjectName("ResultCell")
            local.setAlignment(Qt.AlignmentFlag.AlignCenter)
            vis = QLabel("--")
            vis.setObjectName("ResultCell")
            vis.setAlignment(Qt.AlignmentFlag.AlignCenter)
            grid.addWidget(name, row, 0)
            grid.addWidget(local, row, 1)
            grid.addWidget(vis, row, 2)
            self.cells[key] = (local, vis)

        layout.addLayout(grid)

    def set_values(self, local_data, visit_data):
        for key, (local_lbl, vis_lbl) in self.cells.items():
            local_lbl.setText(str(local_data.get(key, 0)))
            vis_lbl.setText(str(visit_data.get(key, 0)))

    def clear(self):
        for local_lbl, vis_lbl in self.cells.values():
            local_lbl.setText("--")
            vis_lbl.setText("--")

class PanelComparacion(QWidget):
    def __init__(self):
        super().__init__()
        self._metric_order = ["corners", "tarjetas", "faltas", "gx"]
        self._metric_labels = {
            "goles": "Goles",
            "corners": "Córners",
            "tarjetas": "Tarjetas",
            "faltas": "Faltas",
            "gx": "GX",
        }

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(8)

        header = QLabel("Comparación de Equipos")
        header.setObjectName("PageTitle")
        layout.addWidget(header)

        subtitle = QLabel(
            "Selecciona liga y equipos para comparar rendimiento, probabilidades y predicciones por categoría."
        )
        subtitle.setObjectName("PageSubtitle")
        subtitle.setWordWrap(True)
        layout.addWidget(subtitle)

        selectors = QHBoxLayout()
        selectors.setSpacing(12)
        self.combo_liga = QComboBox()
        self.combo_liga.setMinimumWidth(180)
        selectors.addWidget(_field_widget("Liga", self.combo_liga))

        self.combo_local = QComboBox()
        self.combo_local.setMinimumWidth(180)
        selectors.addWidget(_field_widget("Equipo Local", self.combo_local))

        self.combo_visitante = QComboBox()
        self.combo_visitante.setMinimumWidth(180)
        selectors.addWidget(_field_widget("Equipo Visitante", self.combo_visitante))
        selectors.addStretch()
        layout.addLayout(selectors)

        self.tabs = QTabWidget()
        self.tabs.setObjectName("ComparisonTabs")
        self.tabs.setDocumentMode(True)
        layout.addWidget(self.tabs, 1)

        self.goals_view = self._build_goals_tab()
        self.tabs.addTab(self.goals_view["root"], "Goles")

        self.metric_views = {}
        for key in self._metric_order:
            view = self._build_metric_tab(key, self._metric_labels[key])
            self.metric_views[key] = view
            self.tabs.addTab(view["root"], self._metric_labels[key])

        self.combo_liga.currentIndexChanged.connect(self._on_liga_change)
        self.combo_local.currentIndexChanged.connect(self._actualizar)
        self.combo_visitante.currentIndexChanged.connect(self._actualizar)

        self._cargar_ligas()
        self._limpiar_tarjetas()

    def _wrap_scroll(self, content):
        scroll = QScrollArea()
        scroll.setObjectName("ComparisonScroll")
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setWidget(content)
        return scroll

    def _build_goals_tab(self):
        content = QWidget()
        content.setObjectName("ComparisonContent")
        root_layout = QVBoxLayout(content)
        root_layout.setContentsMargins(4, 4, 4, 4)
        root_layout.setSpacing(8)

        top = QHBoxLayout()
        top.setSpacing(10)
        kpi_local = _KpiCard("Esperado local", "local")
        kpi_vis = _KpiCard("Esperado visitante", "visitante")
        kpi_total = _KpiCard("Total esperado", "total")
        for w in (kpi_local, kpi_vis, kpi_total):
            top.addWidget(w, 1)
        root_layout.addLayout(top)

        prob_grid = QGridLayout()
        prob_grid.setHorizontalSpacing(10)
        prob_grid.setVerticalSpacing(8)
        over = _ProbBar("Over", "over")
        under = _ProbBar("Under", "under")
        both = _InfoCard("Ambos anotan", "success")
        none = _InfoCard("Nadie anota", "danger")
        prob_grid.addWidget(_wrap_card(over), 0, 0)
        prob_grid.addWidget(_wrap_card(under), 0, 1)
        prob_grid.addWidget(both, 1, 0)
        prob_grid.addWidget(none, 1, 1)
        root_layout.addLayout(prob_grid)

        result_bar = _SegmentedResultBar()
        root_layout.addWidget(result_bar)

        dist_row = QHBoxLayout()
        dist_row.setSpacing(10)
        dist_local = _DistributionCard("Local", "local")
        dist_vis = _DistributionCard("Visitante", "visitante")
        dist_row.addWidget(dist_local, 1)
        dist_row.addWidget(dist_vis, 1)
        root_layout.addLayout(dist_row)

        score_card = _InfoCard("Marcador más probable", "accent")
        score_card.value.setObjectName("ScoreValue")
        root_layout.addWidget(score_card)

        root_layout.addStretch()
        return {
            "root": self._wrap_scroll(content),
            "kpi_local": kpi_local,
            "kpi_vis": kpi_vis,
            "kpi_total": kpi_total,
            "over": over,
            "under": under,
            "both": both,
            "none": none,
            "result_bar": result_bar,
            "dist_local": dist_local,
            "dist_vis": dist_vis,
            "score": score_card,
        }

    def _build_metric_tab(self, key, label):
        content = QWidget()
        content.setObjectName("ComparisonContent")
        root_layout = QVBoxLayout(content)
        root_layout.setContentsMargins(4, 4, 4, 4)
        root_layout.setSpacing(8)

        hist_row = QHBoxLayout()
        hist_row.setSpacing(10)
        hist_local = _MetricHistoryCard("Local")
        hist_vis = _MetricHistoryCard("Visitante")
        hist_row.addWidget(hist_local, 1)
        hist_row.addWidget(hist_vis, 1)
        root_layout.addLayout(hist_row)

        result_card = _ResultHistoryCard()
        root_layout.addWidget(result_card)

        pred_row = QHBoxLayout()
        pred_row.setSpacing(10)
        kpi_local = _KpiCard("Esperado local", "local")
        kpi_vis = _KpiCard("Esperado visitante", "visitante")
        kpi_total = _KpiCard("Total esperado", "total")
        for w in (kpi_local, kpi_vis, kpi_total):
            pred_row.addWidget(w, 1)
        root_layout.addLayout(pred_row)

        ou_row = QHBoxLayout()
        ou_row.setSpacing(10)
        over = _ProbBar("Over", "over")
        under = _ProbBar("Under", "under")
        ou_row.addWidget(_wrap_card(over), 1)
        ou_row.addWidget(_wrap_card(under), 1)
        root_layout.addLayout(ou_row)

        result_bar = _SegmentedResultBar()
        root_layout.addWidget(result_bar)

        root_layout.addStretch()
        return {
            "root": self._wrap_scroll(content),
            "label": label,
            "key": key,
            "hist_local": hist_local,
            "hist_vis": hist_vis,
            "result_card": result_card,
            "kpi_local": kpi_local,
            "kpi_vis": kpi_vis,
            "kpi_total": kpi_total,
            "over": over,
            "under": under,
            "result_bar": result_bar,
        }

    def _cargar_ligas(self):
        self.combo_liga.clear()
        self.combo_liga.addItem("Seleccionar Liga", None)
        for liga in Liga.listar():
            self.combo_liga.addItem(liga["nombre"], liga["id"])

    def _on_liga_change(self):
        liga_id = self.combo_liga.currentData()
        self.combo_local.clear()
        self.combo_visitante.clear()
        self.combo_local.addItem("Seleccionar Equipo", None)
        self.combo_visitante.addItem("Seleccionar Equipo", None)
        if liga_id is not None:
            for eq in Equipo.listar_por_liga(liga_id):
                self.combo_local.addItem(eq["nombre"], eq["id"])
                self.combo_visitante.addItem(eq["nombre"], eq["id"])
        self._limpiar_tarjetas()

    def _limpiar_tarjetas(self):
        gv = self.goals_view
        gv["kpi_local"].set_value("--", "Local")
        gv["kpi_vis"].set_value("--", "Visitante")
        gv["kpi_total"].set_value("--", "Partido")
        gv["over"].clear()
        gv["under"].clear()
        gv["both"].set_value("--%")
        gv["none"].set_value("--%")
        gv["result_bar"].clear()
        gv["dist_local"].clear()
        gv["dist_vis"].clear()
        gv["dist_local"].set_title("Local")
        gv["dist_vis"].set_title("Visitante")
        gv["score"].set_value("--", "Selecciona equipos para ver la predicción")

        for key, view in self.metric_views.items():
            view["hist_local"].clear()
            view["hist_vis"].clear()
            view["result_card"].clear()
            view["kpi_local"].set_value("--", "Local")
            view["kpi_vis"].set_value("--", "Visitante")
            view["kpi_total"].set_value("--", "Partido")
            view["over"].clear()
            view["under"].clear()
            view["result_bar"].clear()

    def _actualizar(self):
        vid = self.combo_visitante.currentData()
        lid = self.combo_local.currentData()
        liga_id = self.combo_liga.currentData()

        if vid is None or lid is None:
            self._limpiar_tarjetas()
            self.goals_view["score"].set_value("--", "Selecciona liga y equipos para ver la comparación")
            return

        if vid == lid:
            self._limpiar_tarjetas()
            self.goals_view["score"].set_value("--", "Los equipos deben ser distintos")
            return

        data = Estadisticas.comparar_equipos(lid, vid, liga_id)
        pred = Estadisticas.predecir_enfrentamiento(lid, vid, liga_id)
        if data is None or pred is None:
            self._limpiar_tarjetas()
            self.goals_view["score"].set_value("--", "No hay datos para estos equipos")
            return

        local_name = data["local"]["nombre"]
        visit_name = data["visitante"]["nombre"]

        gv = self.goals_view
        g = pred["goles"]
        gv["kpi_local"].set_value(g["e_local"], local_name)
        gv["kpi_vis"].set_value(g["e_vis"], visit_name)
        gv["kpi_total"].set_value(g["total"], "Partido")
        gv["over"].set_value(g["prob_over"], g["threshold"])
        gv["under"].set_value(g["prob_under"], g["threshold"])
        gv["both"].set_value(f"{g['prob_both_score']}%")
        gv["none"].set_value(f"{g['prob_none_score']}%")
        gv["result_bar"].set_values(local_name, g["prob_local_more"], g["prob_draw"], visit_name, g["prob_vis_more"])
        gv["dist_local"].set_title(local_name)
        gv["dist_vis"].set_title(visit_name)
        gv["dist_local"].set_values(g["distribucion"])
        gv["dist_vis"].set_values(g["distribucion"])
        ml = g["most_likely_score"]
        gv["score"].set_value(f"{ml['local']} - {ml['visitante']}", f"Probabilidad: {ml['prob'] * 100:.1f}%")

        for key, view in self.metric_views.items():
            local_metric = data["local"][key]
            visit_metric = data["visitante"][key]
            pred_metric = pred[key]

            view["hist_local"].set_team_name(local_name)
            view["hist_vis"].set_team_name(visit_name)
            view["hist_local"].set_values(local_metric)
            view["hist_vis"].set_values(visit_metric)
            view["result_card"].set_values(local_metric, visit_metric)

            view["kpi_local"].set_value(pred_metric["e_local"], local_name)
            view["kpi_vis"].set_value(pred_metric["e_vis"], visit_name)
            view["kpi_total"].set_value(pred_metric["total"], "Partido")
            view["over"].set_value(pred_metric["prob_over"], pred_metric["threshold"])
            view["under"].set_value(pred_metric["prob_under"], pred_metric["threshold"])
            view["result_bar"].set_values(
                local_name, pred_metric["prob_local_more"], pred_metric["prob_draw"], visit_name, pred_metric["prob_vis_more"]
            )


def _wrap_card(widget):
    card = QFrame()
    card.setObjectName("Card")
    layout = QVBoxLayout(card)
    layout.setContentsMargins(10, 8, 10, 8)
    layout.setSpacing(0)
    layout.addWidget(widget)
    return card


def _field_widget(label_text, combo):
    w = QWidget()
    layout = QVBoxLayout(w)
    layout.setContentsMargins(0, 0, 0, 0)
    layout.setSpacing(4)
    lbl = QLabel(label_text)
    lbl.setObjectName("FieldLabel")
    layout.addWidget(lbl)
    layout.addWidget(combo)
    return w
