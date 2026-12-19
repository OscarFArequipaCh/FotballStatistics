from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox, QFrame, QHBoxLayout, QHeaderView, QLabel, QSizePolicy,
    QSplitter, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget,
)
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure

from controllers.estadisticas import Estadisticas
from models.liga import Liga
from views.theme import COLORS


class MplCanvas(FigureCanvasQTAgg):
    def __init__(self):
        fig = Figure(figsize=(6, 4), constrained_layout=True)
        fig.patch.set_facecolor(COLORS["surface"])
        super().__init__(fig)
        self.setObjectName("StatsCanvas")


class PanelStats(QWidget):
    def __init__(self):
        super().__init__()

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 16)
        layout.setSpacing(10)

        header_layout = QHBoxLayout()
        header_layout.setSpacing(16)

        titles = QVBoxLayout()
        titles.setSpacing(2)
        header = QLabel("Estadísticas")
        header.setObjectName("PageTitle")
        subtitle = QLabel("Indicadores globales y rendimiento por equipo.")
        subtitle.setObjectName("PageSubtitle")
        titles.addWidget(header)
        titles.addWidget(subtitle)
        header_layout.addLayout(titles)
        header_layout.addStretch()

        filtros = QHBoxLayout()
        filtros.setSpacing(8)

        lbl_filtrar = QLabel("Liga:")
        filtros.addWidget(lbl_filtrar)
        self.combo_liga = QComboBox()
        self.combo_liga.setMinimumWidth(160)
        self.combo_liga.addItem("Todas", None)
        for liga in Liga.listar():
            self.combo_liga.addItem(liga["nombre"], liga["id"])
        self.combo_liga.currentIndexChanged.connect(self.cargar_stats)
        filtros.addWidget(self.combo_liga)

        lbl_grafico = QLabel("Gráfico:")
        filtros.addWidget(lbl_grafico)
        self.combo_grafico = QComboBox()
        self.combo_grafico.setMinimumWidth(200)
        self.combo_grafico.addItem("Puntos", "puntos")
        self.combo_grafico.addItem("Prom. Goles a Favor", "prom_gf")
        self.combo_grafico.addItem("Prom. Goles en Contra", "prom_gc")
        self.combo_grafico.addItem("Diferencia de Gol", "dg")
        self.combo_grafico.addItem("Prom. Corners", "prom_corners")
        self.combo_grafico.addItem("Prom. Tarjetas", "prom_tarjetas")
        self.combo_grafico.addItem("Prom. Faltas", "prom_faltas")
        self.combo_grafico.addItem("Prom. GX", "prom_gx")
        self.combo_grafico.addItem("% Victorias", "porc_victorias")
        self.combo_grafico.currentIndexChanged.connect(self._actualizar_grafico)
        filtros.addWidget(self.combo_grafico)

        header_layout.addLayout(filtros)
        layout.addLayout(header_layout)

        self.frame_resumen = QHBoxLayout()
        self.frame_resumen.setSpacing(10)
        self.labels_resumen = {}
        for key, label in [
            ("total_partidos", "Partidos"),
            ("prom_goles_partido", "Goles/Partido"),
            ("prom_corners_partido", "Corners/Partido"),
            ("prom_faltas_partido", "Faltas/Partido"),
            ("prom_gx_partido", "GX/Partido"),
        ]:
            card = QFrame()
            card.setObjectName("SummaryCard")
            card.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)

            card_layout = QVBoxLayout(card)
            card_layout.setContentsMargins(8, 8, 8, 8)
            card_layout.setSpacing(4)

            lbl_valor = QLabel("0")
            lbl_valor.setObjectName("KpiValue")
            lbl_valor.setAlignment(Qt.AlignmentFlag.AlignCenter)

            lbl_titulo = QLabel(label)
            lbl_titulo.setObjectName("KpiTitle")
            lbl_titulo.setAlignment(Qt.AlignmentFlag.AlignCenter)

            card_layout.addWidget(lbl_valor)
            card_layout.addWidget(lbl_titulo)
            self.labels_resumen[key] = lbl_valor
            self.frame_resumen.addWidget(card)
        layout.addLayout(self.frame_resumen)

        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.setChildrenCollapsible(False)
        splitter.setHandleWidth(6)

        table_card = QFrame()
        table_card.setObjectName("Card")
        table_card.setMinimumWidth(520)
        table_layout = QVBoxLayout(table_card)
        table_layout.setContentsMargins(10, 10, 10, 10)
        table_layout.setSpacing(6)

        self.tabla = QTableWidget()
        self.tabla.setObjectName("DataTable")
        headers = [
            "Equipo", "PJ", "PG", "PE", "PP",
            "GF", "GC", "DG", "Pts",
            "Prom.Pts", "Prom.GF", "Prom.GC",
            "Prom.Corners", "Prom.Tarjetas",
            "Prom.Faltas", "Prom.GX", "% Victorias",
        ]
        self.tabla.setColumnCount(len(headers))
        self.tabla.setHorizontalHeaderLabels(headers)
        self.tabla.verticalHeader().setVisible(False)
        self.tabla.setAlternatingRowColors(True)
        self.tabla.setSelectionBehavior(QTableWidget.SelectRows)
        self.tabla.setEditTriggers(QTableWidget.NoEditTriggers)

        table_header = self.tabla.horizontalHeader()
        table_header.setStretchLastSection(False)
        table_header.setMinimumSectionSize(55)
        table_header.setSectionResizeMode(0, QHeaderView.Stretch)
        for col in range(1, len(headers)):
            table_header.setSectionResizeMode(col, QHeaderView.ResizeToContents)
        table_layout.addWidget(self.tabla)

        chart_card = QFrame()
        chart_card.setObjectName("Card")
        chart_card.setMinimumWidth(320)
        chart_layout = QVBoxLayout(chart_card)
        chart_layout.setContentsMargins(10, 10, 10, 10)
        chart_layout.setSpacing(6)

        self.canvas = MplCanvas()
        self.canvas.setMinimumHeight(280)
        self.canvas.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        chart_layout.addWidget(self.canvas)

        splitter.addWidget(table_card)
        splitter.addWidget(chart_card)
        splitter.setStretchFactor(0, 3)
        splitter.setStretchFactor(1, 2)
        layout.addWidget(splitter, 1)

    def cargar_stats(self):
        liga_id = self.combo_liga.currentData()
        stats = Estadisticas(liga_id=liga_id)

        resumen = stats.resumen_global()
        for key, lbl in self.labels_resumen.items():
            lbl.setText(str(resumen.get(key, 0)))

        equipos_stats = stats.estadisticas_por_equipo()
        self.tabla.setRowCount(0)
        for e in equipos_stats:
            row = self.tabla.rowCount()
            self.tabla.insertRow(row)
            for col, campo in enumerate([
                "equipo", "pj", "pg", "pe", "pp",
                "gf", "gc", "dg", "puntos",
                "prom_puntos", "prom_gf", "prom_gc",
                "prom_corners", "prom_tarjetas",
                "prom_faltas", "prom_gx", "porc_victorias",
            ]):
                val = e.get(campo, "")
                item = QTableWidgetItem(str(val))
                if col > 0:
                    item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                else:
                    item.setToolTip(str(val))
                self.tabla.setItem(row, col, item)

        self._actualizar_grafico()

    def _style_axes(self, ax):
        ax.set_facecolor(COLORS["surface"])
        for spine in ax.spines.values():
            spine.set_color(COLORS["border"])
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.tick_params(colors=COLORS["text_secondary"], labelsize=9)
        ax.xaxis.label.set_color(COLORS["text_secondary"])
        ax.yaxis.label.set_color(COLORS["text_secondary"])
        ax.grid(axis="x", color=COLORS["border"], alpha=0.35, linestyle="--")
        ax.set_axisbelow(True)

    def _actualizar_grafico(self):
        liga_id = self.combo_liga.currentData()
        tipo = self.combo_grafico.currentData()
        stats = Estadisticas(liga_id=liga_id)
        nombres, valores = stats.datos_para_grafico(tipo)

        self.canvas.figure.clear()
        self.canvas.figure.patch.set_facecolor(COLORS["surface"])
        ax = self.canvas.figure.add_subplot(111)
        self._style_axes(ax)

        if nombres:
            bars = ax.barh(
                range(len(nombres)), valores,
                color=COLORS["accent"], edgecolor=COLORS["accent_teal"], linewidth=0.5,
            )
            ax.set_yticks(range(len(nombres)))
            ax.set_yticklabels(nombres)
            ax.set_xlabel(tipo.replace("_", " ").title())
            ax.invert_yaxis()

            for bar, val in zip(bars, valores):
                ax.text(
                    bar.get_width() + max(valores) * 0.01,
                    bar.get_y() + bar.get_height() / 2,
                    str(val), va="center", fontsize=9, color=COLORS["text_primary"],
                )
        else:
            ax.text(
                0.5, 0.5, "Sin datos", ha="center", va="center",
                fontsize=14, color=COLORS["text_secondary"], transform=ax.transAxes,
            )

        self.canvas.draw()
