from PySide6.QtCore import QSize, Qt
from PySide6.QtWidgets import (
    QComboBox, QDialog, QDialogButtonBox, QFormLayout, QHBoxLayout,
    QHeaderView, QLabel, QLineEdit, QMessageBox, QPushButton,
    QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget,
)

from models.equipo import Equipo
from models.liga import Liga
from views.theme import standard_icon


class DialogoEquipo(QDialog):
    def __init__(self, parent=None, equipo=None):
        super().__init__(parent)
        self.equipo = equipo
        self.setObjectName("CrudDialog")
        self.setWindowTitle("Nuevo Equipo" if equipo is None else "Editar Equipo")
        self.setMinimumWidth(420)

        layout = QFormLayout(self)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(10)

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

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.button(QDialogButtonBox.Cancel).setProperty("variant", "secondary")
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
        layout.setContentsMargins(16, 12, 16, 16)
        layout.setSpacing(10)

        header_layout = QHBoxLayout()
        header_layout.setSpacing(16)

        titles = QVBoxLayout()
        titles.setSpacing(2)
        header = QLabel("Equipos")
        header.setObjectName("PageTitle")
        subtitle = QLabel("Gestiona los equipos y la liga a la que pertenecen.")
        subtitle.setObjectName("PageSubtitle")
        titles.addWidget(header)
        titles.addWidget(subtitle)
        header_layout.addLayout(titles)
        header_layout.addStretch()

        btn_agregar = self._action_button("Agregar Equipo", "SP_DialogApplyButton", "primary")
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
        self.tabla.setColumnCount(3)
        self.tabla.setHorizontalHeaderLabels(["Nombre", "Liga", "ID Liga"])
        self.tabla.setColumnHidden(2, True)
        self.tabla.verticalHeader().setVisible(False)
        self.tabla.setAlternatingRowColors(True)
        self.tabla.setSelectionBehavior(QTableWidget.SelectRows)
        self.tabla.setEditTriggers(QTableWidget.NoEditTriggers)

        table_header = self.tabla.horizontalHeader()
        table_header.setStretchLastSection(False)
        table_header.setSectionResizeMode(0, QHeaderView.Stretch)
        table_header.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        table_header.setSectionResizeMode(2, QHeaderView.ResizeToContents)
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
            QMessageBox.Yes | QMessageBox.No,
        )
        if resp == QMessageBox.Yes:
            Equipo.eliminar(eid)
            self.cargar()
