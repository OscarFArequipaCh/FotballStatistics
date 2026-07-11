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
    def __init__(self, icon, label_text, parent=None):
        super().__init__(parent)
        self.setMinimumWidth(100)
        self.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #ddd;
                border-radius: 10px;
            }
        """)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 6, 4, 6)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(2)

        self.icon_label = QLabel(icon)
        self.icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.icon_label.setStyleSheet("font-size: 24px;")
        layout.addWidget(self.icon_label)

        self.valor = QLabel("0")
        self.valor.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.valor.setStyleSheet("font-size: 36px; font-weight: bold; color: #0f3460;")
        layout.addWidget(self.valor)

        self.desc = QLabel(label_text)
        self.desc.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.desc.setStyleSheet("font-size: 13px; color: #666;")
        layout.addWidget(self.desc)

    def set_valor(self, v):
        self.valor.setText(str(v))


class _TeamCard(QFrame):
    def __init__(self, rol_label, border_color, parent=None):
        super().__init__(parent)
        self.setStyleSheet(f"""
            QFrame {{
                background-color: white;
                border: 2px solid {border_color};
                border-radius: 15px;
                padding: 20px;
            }}
        """)
        layout = QVBoxLayout(self)
        layout.setSpacing(16)

        self.header = QLabel(f"Seleccione equipo ({rol_label})")
        self.header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        f = QFont()
        f.setPointSize(16)
        f.setBold(True)
        self.header.setFont(f)
        self.header.setStyleSheet(f"color: {border_color};")
        layout.addWidget(self.header)

        bars_layout = QHBoxLayout()
        bars_layout.setSpacing(20)

        self.bar1 = _StatBar(f"Córners de {rol_label}", "#ef4444")
        self.bar2 = _StatBar("Total Córners", "#3b82f6")

        bars_layout.addWidget(self.bar1)
        bars_layout.addWidget(self.bar2)
        layout.addLayout(bars_layout)

        counters_layout = QHBoxLayout()
        counters_layout.setSpacing(10)
        counters_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.c_gano = _CardCounter("🏆", "Ganó")
        self.c_empato = _CardCounter("🤝", "Empató")
        self.c_perdio = _CardCounter("❌", "Perdió")

        counters_layout.addWidget(self.c_gano)
        counters_layout.addWidget(self.c_empato)
        counters_layout.addWidget(self.c_perdio)
        layout.addLayout(counters_layout)

    def actualizar(self, data):
        self.header.setText(f"{data['nombre']} ({self.header.text().split('(')[-1]}")

        self.bar1.set_valor(data["corners_rol"], data["prom_rol"], data["pct_rol"])
        self.bar2.set_valor(data["corners_total"], data["prom_total"], data["pct_total"])

        self.c_gano.set_valor(data["gano"])
        self.c_empato.set_valor(data["empato"])
        self.c_perdio.set_valor(data["perdio"])

    def limpiar(self, rol_label):
        self.header.setText(f"Seleccione equipo ({rol_label})")
        self.bar1.limpiar()
        self.bar2.limpiar()
        self.c_gano.set_valor(0)
        self.c_empato.set_valor(0)
        self.c_perdio.set_valor(0)


class _StatBar(QFrame):
    def __init__(self, titulo, color, parent=None):
        super().__init__(parent)
        self._color = color
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(6)

        self.label = QLabel(titulo)
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.label.setStyleSheet("font-size: 13px; color: #555; font-weight: bold;")
        layout.addWidget(self.label)

        self.valor = QLabel("0")
        self.valor.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.valor.setStyleSheet("font-size: 48px; font-weight: bold; color: #0f3460;")
        layout.addWidget(self.valor)

        self.bar = QProgressBar()
        self.bar.setRange(0, 100)
        self.bar.setValue(0)
        self.bar.setTextVisible(False)
        self.bar.setFixedHeight(24)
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

        subtitle = QLabel("Selecciona una liga y dos equipos para comparar sus estadísticas de córners.")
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

        section_title = QLabel("⚑ Estadísticas de Córners")
        section_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        f = QFont()
        f.setPointSize(20)
        f.setBold(True)
        section_title.setFont(f)
        section_title.setStyleSheet("color: #0f3460; margin: 10px 0;")
        scroll_layout.addWidget(section_title)

        cards = QHBoxLayout()
        cards.setSpacing(30)

        self.card_local = _TeamCard("Local", "#16a34a")
        self.card_visitante = _TeamCard("Visitante", "#2563eb")

        cards.addWidget(self.card_local)
        cards.addWidget(self.card_visitante)
        scroll_layout.addLayout(cards)

        self.lbl_vacio = QLabel("Seleccione los equipos para ver la comparación")
        self.lbl_vacio.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_vacio.setStyleSheet("font-size: 16px; color: #999; padding: 40px;")
        scroll_layout.addWidget(self.lbl_vacio)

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
            "equipo obtuvo más, igual o menos córners que su rival en enfrentamientos directos."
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
        self.card_visitante.limpiar("Visitante")
        self.card_local.limpiar("Local")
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

        self.card_local.actualizar(data["local"])
        self.card_visitante.actualizar(data["visitante"])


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
