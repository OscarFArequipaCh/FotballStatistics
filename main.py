import sys
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt
from database.conexion import inicializar_db
from views.main_window import MainWindow


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    try:
        with open("resources/styles.qss", encoding="utf-8") as f:
            app.setStyleSheet(f.read())
    except FileNotFoundError:
        pass

    inicializar_db()

    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
