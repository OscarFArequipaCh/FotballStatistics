from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QStackedWidget, QLabel, QSizePolicy,
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont

from views.panel_ligas import PanelLigas
from views.panel_equipos import PanelEquipos
from views.panel_partidos import PanelPartidos
from views.panel_stats import PanelStats
from views.panel_comparacion import PanelComparacion


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Football Statistics")
        self.setMinimumSize(1200, 700)
        self._setup_ui()

    def _setup_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        layout = QHBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        menu = QWidget()
        menu.setFixedWidth(200)
        style = """
            QWidget { background-color: #1a1a2e; }
            QPushButton {
                color: white; background: transparent;
                border: none; padding: 15px 20px;
                text-align: left; font-size: 14px;
            }
            QPushButton:hover { background-color: #16213e; }
            QPushButton:checked { background-color: #0f3460; font-weight: bold; }
            QLabel { color: white; }
        """
        menu.setStyleSheet(style)
        menu_layout = QVBoxLayout(menu)
        menu_layout.setContentsMargins(0, 0, 0, 0)
        menu_layout.setSpacing(0)

        title = QLabel("⚽ Stats")
        title_font = QFont()
        title_font.setPointSize(20)
        title_font.setBold(True)
        title.setFont(title_font)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("padding: 20px 0; color: #e94560;")
        menu_layout.addWidget(title)

        self._nav_btns = {}
        for key, label in [
            ("partidos", "📋 Partidos"),
            ("equipos", "🏃 Equipos"),
            ("ligas", "🏆 Ligas"),
            ("stats", "📊 Estadísticas"),
            ("comparacion", "⚖ Comparación"),
        ]:
            btn = QPushButton(label)
            btn.setCheckable(True)
            btn.clicked.connect(lambda checked, k=key: self._navigate(k))
            menu_layout.addWidget(btn)
            self._nav_btns[key] = btn

        menu_layout.addStretch()

        self.stack = QStackedWidget()
        self.panel_partidos = PanelPartidos()
        self.panel_equipos = PanelEquipos()
        self.panel_ligas = PanelLigas()
        self.panel_stats = PanelStats()
        self.panel_comparacion = PanelComparacion()

        self.stack.addWidget(self.panel_partidos)
        self.stack.addWidget(self.panel_equipos)
        self.stack.addWidget(self.panel_ligas)
        self.stack.addWidget(self.panel_stats)
        self.stack.addWidget(self.panel_comparacion)

        layout.addWidget(menu)
        layout.addWidget(self.stack)

        self._navigate("partidos")

    def _navigate(self, key):
        for k, btn in self._nav_btns.items():
            btn.setChecked(k == key)
        mapping = {
            "partidos": 0,
            "equipos": 1,
            "ligas": 2,
            "stats": 3,
            "comparacion": 4,
        }
        idx = mapping.get(key, 0)
        self.stack.setCurrentIndex(idx)
        if key == "stats":
            self.panel_stats.cargar_stats()
