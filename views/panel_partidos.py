from PySide6.QtCore import QDate, QSize, Qt
from PySide6.QtWidgets import (
    QComboBox, QDateEdit, QDialog, QDialogButtonBox, QDoubleSpinBox,
    QFormLayout, QFrame, QGridLayout, QHBoxLayout, QHeaderView, QLabel,
    QMessageBox, QPushButton, QSpinBox, QTableWidget, QTableWidgetItem,
    QVBoxLayout, QWidget,
)

from models.equipo import Equipo
from models.liga import Liga
from models.partido import Partido
from views.theme import standard_icon


class DialogoPartido(QDialog):
    def __init__(self, parent=None, partido=None):
        super().__init__(parent)
        self.partido = partido
        self.setObjectName("CrudDialog")
        self.setWindowTitle("Nuevo Partido" if partido is None else "Editar Partido")
        self.setMinimumWidth(640)

        root = QVBoxLayout(self)
        root.setContentsMargins(18, 18, 18, 18)
        root.setSpacing(12)

        self.combo_liga = QComboBox()
        self.combo_local = QComboBox()
        self.combo_visitante = QComboBox()
        for combo in (self.combo_liga, self.combo_local, self.combo_visitante):
            combo.setMinimumWidth(180)

        for liga in Liga.listar():
            self.combo_liga.addItem(liga["nombre"], liga["id"])

        self.combo_liga.currentIndexChanged.connect(self._actualizar_equipos)

        self.fecha = QDateEdit()
        self.fecha.setCalendarPopup(True)
        self.fecha.setDate(QDate.currentDate())
        self.fecha.setMaximumWidth(160)

        match_box = QFrame()
        match_box.setObjectName("Card")
        match_layout = QFormLayout(match_box)
        match_layout.setContentsMargins(12, 12, 12, 12)
        match_layout.setSpacing(8)
        match_layout.addRow("Liga:", self.combo_liga)
        match_layout.addRow("Fecha:", self.fecha)
        match_layout.addRow("Local:", self.combo_local)
        match_layout.addRow("Visitante:", self.combo_visitante)
        root.addWidget(match_box)

        self.goles_local = QSpinBox()
        self.goles_visitante = QSpinBox()
        for s in (self.goles_local, self.goles_visitante):
            s.setRange(0, 99)
            s.setMaximumWidth(100)

        score_box = QFrame()
        score_box.setObjectName("Card")
        score_layout = QGridLayout(score_box)
        score_layout.setContentsMargins(12, 12, 12, 12)
        score_layout.setHorizontalSpacing(16)
        score_layout.setVerticalSpacing(8)
        score_layout.addWidget(QLabel("Goles Local:"), 0, 0)
        score_layout.addWidget(self.goles_local, 0, 1)
        score_layout.addWidget(QLabel("Goles Visitante:"), 0, 2)
        score_layout.addWidget(self.goles_visitante, 0, 3)
        root.addWidget(score_box)

        self.corners_local = QSpinBox()
        self.corners_visitante = QSpinBox()
        self.tarjetas_local = QSpinBox()
        self.tarjetas_visitante = QSpinBox()
        self.faltas_local = QSpinBox()
        self.faltas_visitante = QSpinBox()
        for s in (self.corners_local, self.corners_visitante,
                  self.tarjetas_local, self.tarjetas_visitante,
                  self.faltas_local, self.faltas_visitante):
            s.setRange(0, 999)
            s.setMaximumWidth(100)

        self.gx_local = QDoubleSpinBox()
        self.gx_visitante = QDoubleSpinBox()
        for s in (self.gx_local, self.gx_visitante):
            s.setRange(0, 10)
            s.setDecimals(2)
            s.setSingleStep(0.1)
            s.setMaximumWidth(100)

        stats_box = QFrame()
        stats_box.setObjectName("Card")
        stats_layout = QGridLayout(stats_box)
        stats_layout.setContentsMargins(12, 12, 12, 12)
        stats_layout.setHorizontalSpacing(16)
        stats_layout.setVerticalSpacing(8)

        stats_rows = [
            ("Córners Local:", self.corners_local, "Córners Visitante:", self.corners_visitante),
            ("Tarjetas Local:", self.tarjetas_local, "Tarjetas Visitante:", self.tarjetas_visitante),
            ("Faltas Local:", self.faltas_local, "Faltas Visitante:", self.faltas_visitante),
            ("GX Local:", self.gx_local, "GX Visitante:", self.gx_visitante),
        ]
        for row, (label_local, field_local, label_visitante, field_visitante) in enumerate(stats_rows):
            stats_layout.addWidget(QLabel(label_local), row, 0)
            stats_layout.addWidget(field_local, row, 1)
            stats_layout.addWidget(QLabel(label_visitante), row, 2)
            stats_layout.addWidget(field_visitante, row, 3)
        root.addWidget(stats_box)

        if partido:
            self.combo_liga.setCurrentIndex(self.combo_liga.findData(partido["liga_id"]))
            self._actualizar_equipos()
            self.combo_local.setCurrentIndex(self.combo_local.findData(partido["local_id"]))
            self.combo_visitante.setCurrentIndex(self.combo_visitante.findData(partido["visitante_id"]))
            self.fecha.setDate(QDate.fromString(partido["fecha"], "yyyy-MM-dd"))
            self.goles_local.setValue(partido["goles_local"])
            self.goles_visitante.setValue(partido["goles_visitante"])
            self.corners_local.setValue(partido["corners_local"])
            self.corners_visitante.setValue(partido["corners_visitante"])
            self.tarjetas_local.setValue(partido["tarjetas_local"])
            self.tarjetas_visitante.setValue(partido["tarjetas_visitante"])
            self.faltas_local.setValue(partido["faltas_local"])
            self.faltas_visitante.setValue(partido["faltas_visitante"])
            self.gx_local.setValue(partido["gx_local"])
            self.gx_visitante.setValue(partido["gx_visitante"])
        else:
            self._actualizar_equipos()

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.button(QDialogButtonBox.Cancel).setProperty("variant", "secondary")
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        root.addWidget(buttons)

    def _actualizar_equipos(self):
        liga_id = self.combo_liga.currentData()
        self.combo_local.clear()
        self.combo_visitante.clear()
        for eq in Equipo.listar_por_liga(liga_id):
            self.combo_local.addItem(eq["nombre"], eq["id"])
            self.combo_visitante.addItem(eq["nombre"], eq["id"])

    def datos(self):
        return (
            self.combo_liga.currentData(),
            self.combo_local.currentData(),
            self.combo_visitante.currentData(),
            self.fecha.date().toString("yyyy-MM-dd"),
            self.goles_local.value(),
            self.goles_visitante.value(),
            self.corners_local.value(),
            self.corners_visitante.value(),
            self.tarjetas_local.value(),
            self.tarjetas_visitante.value(),
            self.faltas_local.value(),
            self.faltas_visitante.value(),
            self.gx_local.value(),
            self.gx_visitante.value(),
        )


class PanelPartidos(QWidget):
    def __init__(self):
        super().__init__()

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 16)
        layout.setSpacing(10)

        header_layout = QHBoxLayout()
        header_layout.setSpacing(16)

        titles = QVBoxLayout()
        titles.setSpacing(2)
        header = QLabel("Partidos")
        header.setObjectName("PageTitle")
        subtitle = QLabel("Registra, consulta y analiza los encuentros disputados.")
        subtitle.setObjectName("PageSubtitle")
        titles.addWidget(header)
        titles.addWidget(subtitle)
        header_layout.addLayout(titles)
        header_layout.addStretch()

        btn_agregar = self._action_button("Agregar Partido", "SP_DialogApplyButton", "primary")
        btn_editar = self._action_button("Editar", "SP_FileDialogDetailedView", "secondary")
        btn_eliminar = self._action_button("Eliminar", "SP_TrashIcon", "danger", "SP_DialogCancelButton")
        btn_importar_excel = self._action_button("Importar Excel", "SP_DialogOpenButton", "secondary")

        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(8)
        btn_layout.addWidget(btn_agregar)
        btn_layout.addWidget(btn_editar)
        btn_layout.addWidget(btn_eliminar)
        btn_layout.addWidget(btn_importar_excel)
        header_layout.addLayout(btn_layout)
        layout.addLayout(header_layout)

        self.tabla = QTableWidget()
        self.tabla.setObjectName("DataTable")
        headers = [
            "Fecha", "Liga", "Local", "Visitante",
            "Resultado",
            "C.Local", "C.Vis",
            "T.Local", "T.Vis",
            "F.Local", "F.Vis",
            "GX.Local", "GX.Vis",
        ]
        self.tabla.setColumnCount(len(headers))
        self.tabla.setHorizontalHeaderLabels(headers)
        self.tabla.verticalHeader().setVisible(False)
        self.tabla.setAlternatingRowColors(True)
        self.tabla.setSelectionBehavior(QTableWidget.SelectRows)
        self.tabla.setEditTriggers(QTableWidget.NoEditTriggers)

        table_header = self.tabla.horizontalHeader()
        table_header.setStretchLastSection(False)
        table_header.setMinimumSectionSize(70)
        for col in (1, 2, 3):
            table_header.setSectionResizeMode(col, QHeaderView.Stretch)
        for col in (0, 4, 5, 6, 7, 8, 9, 10, 11, 12):
            table_header.setSectionResizeMode(col, QHeaderView.ResizeToContents)
        layout.addWidget(self.tabla)

        btn_agregar.clicked.connect(self._agregar)
        btn_editar.clicked.connect(self._editar)
        btn_eliminar.clicked.connect(self._eliminar)
        btn_importar_excel.clicked.connect(self._importar_excel)

        self.cargar()

    def _action_button(self, text, icon_name, variant, fallback="SP_FileIcon"):
        btn = QPushButton(text)
        btn.setProperty("variant", variant)
        btn.setIcon(standard_icon(icon_name, fallback))
        btn.setIconSize(QSize(16, 16))
        return btn

    def cargar(self):
        self.tabla.setRowCount(0)
        for p in Partido.listar():
            row = self.tabla.rowCount()
            self.tabla.insertRow(row)
            self.tabla.setItem(row, 0, QTableWidgetItem(p["fecha"]))
            self.tabla.setItem(row, 1, QTableWidgetItem(p["liga_nombre"]))
            self.tabla.setItem(row, 2, QTableWidgetItem(p["local_nombre"]))
            self.tabla.setItem(row, 3, QTableWidgetItem(p["visitante_nombre"]))
            resultado = f"{p['goles_local']} - {p['goles_visitante']}"
            self.tabla.setItem(row, 4, QTableWidgetItem(resultado))
            self.tabla.setItem(row, 5, QTableWidgetItem(str(p["corners_local"])))
            self.tabla.setItem(row, 6, QTableWidgetItem(str(p["corners_visitante"])))
            self.tabla.setItem(row, 7, QTableWidgetItem(str(p["tarjetas_local"])))
            self.tabla.setItem(row, 8, QTableWidgetItem(str(p["tarjetas_visitante"])))
            self.tabla.setItem(row, 9, QTableWidgetItem(str(p["faltas_local"])))
            self.tabla.setItem(row, 10, QTableWidgetItem(str(p["faltas_visitante"])))
            self.tabla.setItem(row, 11, QTableWidgetItem(str(p["gx_local"])))
            self.tabla.setItem(row, 12, QTableWidgetItem(str(p["gx_visitante"])))

            for col in (0, 4, 5, 6, 7, 8, 9, 10, 11, 12):
                self.tabla.item(row, col).setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            for col in (1, 2, 3):
                item = self.tabla.item(row, col)
                item.setToolTip(item.text())

            self.tabla.item(row, 0).setData(Qt.UserRole, p["id"])

    def _partido_seleccionado(self):
        row = self.tabla.currentRow()
        if row < 0:
            return None
        return self.tabla.item(row, 0).data(Qt.UserRole)

    def _agregar(self):
        dlg = DialogoPartido(self)
        if dlg.exec():
            datos = dlg.datos()
            Partido.crear(*datos)
            self.cargar()

    def _editar(self):
        pid = self._partido_seleccionado()
        if pid is None:
            return
        partido = Partido.obtener(pid)
        dlg = DialogoPartido(self, partido)
        if dlg.exec():
            datos = dlg.datos()
            Partido.actualizar(pid, *datos)
            self.cargar()

    def _eliminar(self):
        pid = self._partido_seleccionado()
        if pid is None:
            return
        resp = QMessageBox.question(
            self, "Confirmar", "¿Eliminar este partido?",
            QMessageBox.Yes | QMessageBox.No,
        )
        if resp == QMessageBox.Yes:
            Partido.eliminar(pid)
            self.cargar()

    def _importar_excel(self):
        from views.dialogo_importar import DialogoImportarExcel

        dlg = DialogoImportarExcel(self)
        if dlg.exec():
            self.cargar()
