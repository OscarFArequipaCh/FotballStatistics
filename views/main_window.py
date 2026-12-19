from PySide6.QtCore import QSize, Qt
from PySide6.QtWidgets import (
    QFrame, QHBoxLayout, QLabel, QMainWindow, QPushButton,
    QStackedWidget, QStyle, QVBoxLayout, QWidget,
)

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
        central.setObjectName("MainContent")
        self.setCentralWidget(central)

        layout = QHBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        menu = QFrame(central)
        menu.setObjectName("Sidebar")
        menu.setFixedWidth(190)
        menu_layout = QVBoxLayout(menu)
        menu_layout.setContentsMargins(0, 0, 0, 0)
        menu_layout.setSpacing(0)

        title = QLabel("Football Stats", menu)
        title.setObjectName("AppTitle")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        menu_layout.addWidget(title)

        nav_items = [
            ("partidos", "Partidos", "SP_DialogOpenButton"),
            ("equipos", "Equipos", "SP_FileDialogDetailedView"),
            ("ligas", "Ligas", "SP_DialogApplyButton"),
            ("stats", "Estadísticas", "SP_FileDialogInfoView"),
            ("comparacion", "Comparación", "SP_FileDialogListView"),
        ]

        self._nav_btns = {}
        for key, label, icon_name in nav_items:
            btn = QPushButton(label, menu)
            btn.setObjectName("NavButton")
            btn.setCheckable(True)
            btn.setIcon(self.style().standardIcon(getattr(QStyle, icon_name, QStyle.SP_FileIcon)))
            btn.setIconSize(QSize(18, 18))
            btn.clicked.connect(lambda checked=False, k=key: self._navigate(k))
            menu_layout.addWidget(btn)
            self._nav_btns[key] = btn

        menu_layout.addStretch()

        self.stack = QStackedWidget(central)
        self.stack.setObjectName("ContentStack")

        self.panel_partidos = PanelPartidos()
        self.panel_equipos = PanelEquipos()
        self.panel_ligas = PanelLigas()
        self.panel_stats = PanelStats()
        self.panel_comparacion = PanelComparacion()

        self._pages = {
            "partidos": self.panel_partidos,
            "equipos": self.panel_equipos,
            "ligas": self.panel_ligas,
            "stats": self.panel_stats,
            "comparacion": self.panel_comparacion,
        }
        for widget in self._pages.values():
            self.stack.addWidget(widget)

        layout.addWidget(menu)
        layout.addWidget(self.stack)

        self._navigate("partidos")

    def _navigate(self, key):
        if key not in self._pages:
            return

        for item_key, btn in self._nav_btns.items():
            btn.setChecked(item_key == key)

        page = self._pages[key]
        if self.stack.currentWidget() is not page:
            self.stack.setCurrentWidget(page)

        if key == "stats":
            self.panel_stats.cargar_stats()
