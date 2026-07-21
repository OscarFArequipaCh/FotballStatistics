import sys
import os
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt
from database.conexion import inicializar_db
from views.main_window import MainWindow


def _resource_path(relative):
    if getattr(sys, "frozen", False):
        return os.path.join(sys._MEIPASS, relative)
    return os.path.join(os.path.dirname(__file__), relative)


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    qss_path = _resource_path("resources/styles.qss")
    try:
        with open(qss_path, encoding="utf-8") as f:
            app.setStyleSheet(f.read())
    except FileNotFoundError:
        pass

    inicializar_db()

    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
