from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem,
    QPushButton, QLineEdit, QFormLayout, QDialog, QLabel, QHeaderView,
    QMessageBox, QDialogButtonBox, QComboBox,
)
from PySide6.QtCore import Qt
from models.equipo import Equipo
from models.liga import Liga


class DialogoEquipo(QDialog):
    def __init__(self, parent=None, equipo=None):
        super().__init__(parent)
        self.equipo = equipo
        self.setWindowTitle("Nuevo Equipo" if equipo is None else "Editar Equipo")
        self.setMinimumWidth(400)
        layout = QFormLayout(self)

        self.input_nombre = QLineEdit()
        self.combo_liga = QComboBox()
        for liga in Liga.listar():
            self.combo_liga.addItem(liga["nombre"], liga["id"])

        layout.addRow("Nombre:", self.input_nombre)
        layout.addRow("Liga:", self.combo_liga)

        if equipo:
            self.input_nombre.setText(equipo["nombre"])
            idx = self.combo_liga.findData(equipo["liga_id"])
            if idx >= 0:
                self.combo_liga.setCurrentIndex(idx)

        buttons = QDialogButtonBox(
            QDialogButtonBox.Ok | QDialogButtonBox.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

    def datos(self):
        return (
            self.input_nombre.text().strip(),
            self.combo_liga.currentData(),
        )


class PanelEquipos(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)

        header = QLabel("🏃 Equipos")
        header.setStyleSheet("font-size: 24px; font-weight: bold; color: #1a1a2e;")
        layout.addWidget(header)

        btn_layout = QHBoxLayout()
        btn_agregar = QPushButton("+ Agregar Equipo")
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
        self.tabla.setColumnCount(3)
        self.tabla.setHorizontalHeaderLabels(["Nombre", "Liga", "ID Liga"])
        self.tabla.setColumnHidden(2, True)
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
        for equipo in Equipo.listar():
            row = self.tabla.rowCount()
            self.tabla.insertRow(row)
            self.tabla.setItem(row, 0, QTableWidgetItem(equipo["nombre"]))
            self.tabla.setItem(row, 1, QTableWidgetItem(equipo["liga_nombre"]))
            item_id = QTableWidgetItem(str(equipo["id"]))
            item_id.setData(Qt.UserRole, equipo["id"])
            self.tabla.setItem(row, 2, item_id)

    def _equipo_seleccionado(self):
        row = self.tabla.currentRow()
        if row < 0:
            return None
        return self.tabla.item(row, 2).data(Qt.UserRole)

    def _agregar(self):
        dlg = DialogoEquipo(self)
        if dlg.exec():
            nombre, liga_id = dlg.datos()
            if nombre:
                try:
                    Equipo.crear(nombre, liga_id)
                    self.cargar()
                except Exception as e:
                    QMessageBox.warning(self, "Error", str(e))

    def _editar(self):
        eid = self._equipo_seleccionado()
        if eid is None:
            return
        equipo = Equipo.obtener(eid)
        dlg = DialogoEquipo(self, equipo)
        if dlg.exec():
            nombre, liga_id = dlg.datos()
            if nombre:
                Equipo.actualizar(eid, nombre, liga_id)
                self.cargar()

    def _eliminar(self):
        eid = self._equipo_seleccionado()
        if eid is None:
            return
        resp = QMessageBox.question(
            self, "Confirmar", "¿Eliminar este equipo?",
            QMessageBox.Yes | QMessageBox.No
        )
        if resp == QMessageBox.Yes:
            Equipo.eliminar(eid)
            self.cargar()
