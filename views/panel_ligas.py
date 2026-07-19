from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem,
    QPushButton, QLineEdit, QFormLayout, QDialog, QLabel, QHeaderView,
    QMessageBox, QDialogButtonBox,
)
from PySide6.QtCore import Qt
from models.liga import Liga


class DialogoLiga(QDialog):
    def __init__(self, parent=None, liga=None):
        super().__init__(parent)
        self.liga = liga
        self.setWindowTitle("Nueva Liga" if liga is None else "Editar Liga")
        self.setMinimumWidth(400)
        layout = QFormLayout(self)

        self.input_nombre = QLineEdit()
        self.input_pais = QLineEdit()
        layout.addRow("Nombre:", self.input_nombre)
        layout.addRow("País:", self.input_pais)

        if liga:
            self.input_nombre.setText(liga["nombre"])
            self.input_pais.setText(liga["pais"])

        buttons = QDialogButtonBox(
            QDialogButtonBox.Ok | QDialogButtonBox.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

    def datos(self):
        return self.input_nombre.text().strip(), self.input_pais.text().strip()


class PanelLigas(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)

        header = QLabel("🏆 Ligas")
        header.setStyleSheet("font-size: 24px; font-weight: bold; color: #1a1a2e;")
        layout.addWidget(header)

        btn_layout = QHBoxLayout()
        btn_agregar = QPushButton("+ Agregar Liga")
        btn_editar = QPushButton("✏ Editar")
        btn_eliminar = QPushButton("🗑 Eliminar")
        for b in (btn_agregar, btn_editar, btn_eliminar):
            b.setStyleSheet("padding: 8px 16px;")
        btn_layout.addWidget(btn_agregar)
        btn_layout.addWidget(btn_editar)
        btn_layout.addWidget(btn_eliminar)
        btn_layout.addStretch()
        layout.addLayout(btn_layout)

        self.tabla = QTableWidget()
        self.tabla.setStyleSheet("color: #000;")
        self.tabla.setColumnCount(2)
        self.tabla.setHorizontalHeaderLabels(["Nombre", "País"])
        self.tabla.horizontalHeader().setStretchLastSection(True)
        self.tabla.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.tabla.setSelectionBehavior(QTableWidget.SelectRows)
        self.tabla.setEditTriggers(QTableWidget.NoEditTriggers)
        layout.addWidget(self.tabla)

        btn_agregar.clicked.connect(self._agregar)
        btn_editar.clicked.connect(self._editar)
        btn_eliminar.clicked.connect(self._eliminar)

        self.cargar()

    def cargar(self):
        self.tabla.setRowCount(0)
        for liga in Liga.listar():
            row = self.tabla.rowCount()
            self.tabla.insertRow(row)
            self.tabla.setItem(row, 0, QTableWidgetItem(liga["nombre"]))
            self.tabla.setItem(row, 1, QTableWidgetItem(liga["pais"]))
            self.tabla.item(row, 0).setData(Qt.UserRole, liga["id"])

    def _liga_seleccionada(self):
        row = self.tabla.currentRow()
        if row < 0:
            return None
        return self.tabla.item(row, 0).data(Qt.UserRole)

    def _agregar(self):
        dlg = DialogoLiga(self)
        if dlg.exec():
            nombre, pais = dlg.datos()
            if nombre:
                try:
                    Liga.crear(nombre, pais)
                    self.cargar()
                except Exception as e:
                    QMessageBox.warning(self, "Error", str(e))

    def _editar(self):
        lid = self._liga_seleccionada()
        if lid is None:
            return
        liga = Liga.obtener(lid)
        dlg = DialogoLiga(self, liga)
        if dlg.exec():
            nombre, pais = dlg.datos()
            if nombre:
                Liga.actualizar(lid, nombre, pais)
                self.cargar()

    def _eliminar(self):
        lid = self._liga_seleccionada()
        if lid is None:
            return
        resp = QMessageBox.question(
            self, "Confirmar", "¿Eliminar esta liga?",
            QMessageBox.Yes | QMessageBox.No
        )
        if resp == QMessageBox.Yes:
            Liga.eliminar(lid)
            self.cargar()
