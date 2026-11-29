from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox,
    QTableWidget, QTableWidgetItem, QHeaderView, QSizePolicy,
    QFrame,
)
from PySide6.QtCore import Qt
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure
from controllers.estadisticas import Estadisticas
from models.liga import Liga


class MplCanvas(FigureCanvasQTAgg):
    def __init__(self):
        fig = Figure(figsize=(6, 4), constrained_layout=True)
        super().__init__(fig)


class PanelStats(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)

        header = QLabel("📊 Estadísticas")
        header.setStyleSheet("font-size: 24px; font-weight: bold; color: #1a1a2e;")
        layout.addWidget(header)

        filtros = QHBoxLayout()
        lbl_filtrar = QLabel("Filtrar por Liga:")
        lbl_filtrar.setStyleSheet("color: #333;")
        filtros.addWidget(lbl_filtrar)

        self.combo_liga = QComboBox()
        self.combo_liga.addItem("Todas", None)
        for liga in Liga.listar():
            self.combo_liga.addItem(liga["nombre"], liga["id"])
        self.combo_liga.currentIndexChanged.connect(self.cargar_stats)
        filtros.addWidget(self.combo_liga)

        lbl_grafico = QLabel("Gráfico:")
        lbl_grafico.setStyleSheet("color: #333;")
        filtros.addWidget(lbl_grafico)
        self.combo_grafico = QComboBox()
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

        filtros.addStretch()
        layout.addLayout(filtros)

        # Tarjetas de resumen
        self.frame_resumen = QHBoxLayout()
        self.labels_resumen = {}
        for key, label in [
            ("total_partidos", "Partidos"),
            ("prom_goles_partido", "Goles/Partido"),
            ("prom_corners_partido", "Corners/Partido"),
            ("prom_faltas_partido", "Faltas/Partido"),
            ("prom_gx_partido", "GX/Partido"),
        ]:
            card = QFrame()
            card.setStyleSheet("""
                QFrame {
                    background-color: #f0f0f0;
                    border-radius: 8px;
                    padding: 10px;
                }
            """)
            card_layout = QVBoxLayout(card)
            lbl_valor = QLabel("0")
            lbl_valor.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lbl_valor.setStyleSheet("font-size: 24px; font-weight: bold; color: #0f3460;")
            lbl_titulo = QLabel(label)
            lbl_titulo.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lbl_titulo.setStyleSheet("font-size: 12px; color: #555;")
            card_layout.addWidget(lbl_valor)
            card_layout.addWidget(lbl_titulo)
            self.labels_resumen[key] = lbl_valor
            self.frame_resumen.addWidget(card)
        layout.addLayout(self.frame_resumen)

        # Tabla de estadísticas por equipo
        self.tabla = QTableWidget()
        self.tabla.setStyleSheet("color: #000;")
        headers = [
            "Equipo", "PJ", "PG", "PE", "PP",
            "GF", "GC", "DG", "Pts",
            "Prom.Pts", "Prom.GF", "Prom.GC",
            "Prom.Corners", "Prom.Tarjetas",
            "Prom.Faltas", "Prom.GX", "% Victorias",
        ]
        self.tabla.setColumnCount(len(headers))
        self.tabla.setHorizontalHeaderLabels(headers)
        self.tabla.horizontalHeader().setStretchLastSection(True)
        self.tabla.setSelectionBehavior(QTableWidget.SelectRows)
        self.tabla.setEditTriggers(QTableWidget.NoEditTriggers)
        layout.addWidget(self.tabla)

        # Gráfico
        self.canvas = MplCanvas()
        self.canvas.setMinimumHeight(300)
        layout.addWidget(self.canvas)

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
                self.tabla.setItem(row, col, item)

        self._actualizar_grafico()

    def _actualizar_grafico(self):
        liga_id = self.combo_liga.currentData()
        tipo = self.combo_grafico.currentData()
        stats = Estadisticas(liga_id=liga_id)
        nombres, valores = stats.datos_para_grafico(tipo)

        self.canvas.figure.clear()
        ax = self.canvas.figure.add_subplot(111)

        if nombres:
            bars = ax.barh(range(len(nombres)), valores, color="#0f3460")
            ax.set_yticks(range(len(nombres)))
            ax.set_yticklabels(nombres)
            ax.set_xlabel(tipo.replace("_", " ").title())
            ax.invert_yaxis()

            for bar, val in zip(bars, valores):
                ax.text(
                    bar.get_width() + max(valores) * 0.01,
                    bar.get_y() + bar.get_height() / 2,
                    str(val), va="center", fontsize=9,
                )
        else:
            ax.text(0.5, 0.5, "Sin datos", ha="center", va="center", fontsize=14)

        self.canvas.draw()
