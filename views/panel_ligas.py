from PySide6.QtCore import QSize, Qt
from PySide6.QtWidgets import (
    QDialog, QDialogButtonBox, QFormLayout, QHBoxLayout, QHeaderView,
    QLabel, QLineEdit, QMessageBox, QPushButton, QTableWidget,
    QTableWidgetItem, QVBoxLayout, QWidget,
)

from models.liga import Liga
from views.theme import standard_icon


class DialogoLiga(QDialog):
    def __init__(self, parent=None, liga=None):
        super().__init__(parent)
        self.liga = liga
        self.setObjectName("CrudDialog")
        self.setWindowTitle("Nueva Liga" if liga is None else "Editar Liga")
        self.setMinimumWidth(420)

        layout = QFormLayout(self)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(10)

        self.input_nombre = QLineEdit()
        self.input_pais = QLineEdit()
        layout.addRow("Nombre:", self.input_nombre)
        layout.addRow("País:", self.input_pais)

        if liga:
            self.input_nombre.setText(liga["nombre"])
            self.input_pais.setText(liga["pais"])

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.button(QDialogButtonBox.Cancel).setProperty("variant", "secondary")
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

    def datos(self):
        return self.input_nombre.text().strip(), self.input_pais.text().strip()


class PanelLigas(QWidget):
    def __init__(self):
        super().__init__()

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 16)
        layout.setSpacing(10)

        header_layout = QHBoxLayout()
        header_layout.setSpacing(16)

        titles = QVBoxLayout()
        titles.setSpacing(2)
        header = QLabel("Ligas")
        header.setObjectName("PageTitle")
        subtitle = QLabel("Administra las ligas registradas en el sistema.")
        subtitle.setObjectName("PageSubtitle")
        titles.addWidget(header)
        titles.addWidget(subtitle)
        header_layout.addLayout(titles)
        header_layout.addStretch()

        btn_agregar = self._action_button("Agregar Liga", "SP_DialogApplyButton", "primary")
        btn_editar = self._action_button("Editar", "SP_FileDialogDetailedView", "secondary")
        btn_eliminar = self._action_button("Eliminar", "SP_TrashIcon", "danger", "SP_DialogCancelButton")

        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(8)
        btn_layout.addWidget(btn_agregar)
        btn_layout.addWidget(btn_editar)
        btn_layout.addWidget(btn_eliminar)
        header_layout.addLayout(btn_layout)
        layout.addLayout(header_layout)

        self.tabla = QTableWidget()
        self.tabla.setObjectName("DataTable")
        self.tabla.setColumnCount(2)
        self.tabla.setHorizontalHeaderLabels(["Nombre", "País"])
        self.tabla.verticalHeader().setVisible(False)
        self.tabla.setAlternatingRowColors(True)
        self.tabla.setSelectionBehavior(QTableWidget.SelectRows)
        self.tabla.setEditTriggers(QTableWidget.NoEditTriggers)

        table_header = self.tabla.horizontalHeader()
        table_header.setStretchLastSection(False)
        table_header.setSectionResizeMode(0, QHeaderView.Stretch)
        table_header.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        layout.addWidget(self.tabla)

        btn_agregar.clicked.connect(self._agregar)
        btn_editar.clicked.connect(self._editar)
        btn_eliminar.clicked.connect(self._eliminar)

        self.cargar()

    def _action_button(self, text, icon_name, variant, fallback="SP_FileIcon"):
        btn = QPushButton(text)
        btn.setProperty("variant", variant)
        btn.setIcon(standard_icon(icon_name, fallback))
        btn.setIconSize(QSize(16, 16))
        return btn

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
            QMessageBox.Yes | QMessageBox.No,
        )
        if resp == QMessageBox.Yes:
            Liga.eliminar(lid)
            self.cargar()
