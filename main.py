import sys
from PySide6.QtWidgets import QApplication
from database.conexion import inicializar_db
from views.main_window import MainWindow
from views.theme import apply_app_theme


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    apply_app_theme(app)

    inicializar_db()

    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
