from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem,
    QPushButton, QFormLayout, QDialog, QLabel, QHeaderView,
    QMessageBox, QDialogButtonBox, QComboBox, QSpinBox, QDateEdit,
    QDoubleSpinBox,
)
from PySide6.QtCore import Qt, QDate
from models.partido import Partido
from models.liga import Liga
from models.equipo import Equipo


class DialogoPartido(QDialog):
    def __init__(self, parent=None, partido=None):
        super().__init__(parent)
        self.partido = partido
        self.setWindowTitle("Nuevo Partido" if partido is None else "Editar Partido")
        self.setMinimumWidth(500)
        layout = QFormLayout(self)

        self.combo_liga = QComboBox()
        self.combo_local = QComboBox()
        self.combo_visitante = QComboBox()

        for liga in Liga.listar():
            self.combo_liga.addItem(liga["nombre"], liga["id"])

        self.combo_liga.currentIndexChanged.connect(self._actualizar_equipos)
        layout.addRow("Liga:", self.combo_liga)

        self.fecha = QDateEdit()
        self.fecha.setCalendarPopup(True)
        self.fecha.setDate(QDate.currentDate())
        layout.addRow("Fecha:", self.fecha)

        layout.addRow("Local:", self.combo_local)
        layout.addRow("Visitante:", self.combo_visitante)

        self.goles_local = QSpinBox()
        self.goles_visitante = QSpinBox()
        for s in (self.goles_local, self.goles_visitante):
            s.setRange(0, 99)
        layout.addRow("Goles Local:", self.goles_local)
        layout.addRow("Goles Visitante:", self.goles_visitante)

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

        layout.addRow("Corners Local:", self.corners_local)
        layout.addRow("Corners Visitante:", self.corners_visitante)
        layout.addRow("Tarjetas Local:", self.tarjetas_local)
        layout.addRow("Tarjetas Visitante:", self.tarjetas_visitante)
        layout.addRow("Faltas Local:", self.faltas_local)
        layout.addRow("Faltas Visitante:", self.faltas_visitante)

        self.gx_local = QDoubleSpinBox()
        self.gx_visitante = QDoubleSpinBox()
        for s in (self.gx_local, self.gx_visitante):
            s.setRange(0, 10)
            s.setDecimals(2)
            s.setSingleStep(0.1)
        layout.addRow("GX Local:", self.gx_local)
        layout.addRow("GX Visitante:", self.gx_visitante)

        if partido:
            self.combo_liga.setCurrentIndex(
                self.combo_liga.findData(partido["liga_id"])
            )
            self._actualizar_equipos()
            self.combo_local.setCurrentIndex(
                self.combo_local.findData(partido["local_id"])
            )
            self.combo_visitante.setCurrentIndex(
                self.combo_visitante.findData(partido["visitante_id"])
            )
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

        buttons = QDialogButtonBox(
            QDialogButtonBox.Ok | QDialogButtonBox.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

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
        layout.setContentsMargins(20, 20, 20, 20)

        header = QLabel("📋 Partidos")
        header.setStyleSheet("font-size: 24px; font-weight: bold; color: #1a1a2e;")
        layout.addWidget(header)

        btn_layout = QHBoxLayout()
        btn_agregar = QPushButton("+ Agregar Partido")
        btn_editar = QPushButton("✏ Editar")
        btn_eliminar = QPushButton("🗑 Eliminar")
        btn_importar_excel = QPushButton("📥 Importar Excel")
        for b in (btn_agregar, btn_editar, btn_eliminar, btn_importar_excel):
            b.setStyleSheet("padding: 8px 16px;")
        btn_layout.addWidget(btn_agregar)
        btn_layout.addWidget(btn_editar)
        btn_layout.addWidget(btn_eliminar)
        btn_layout.addWidget(btn_importar_excel)
        btn_layout.addStretch()
        layout.addLayout(btn_layout)

        self.tabla = QTableWidget()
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
        self.tabla.horizontalHeader().setStretchLastSection(True)
        self.tabla.setSelectionBehavior(QTableWidget.SelectRows)
        self.tabla.setEditTriggers(QTableWidget.NoEditTriggers)
        self.tabla.setStyleSheet("color: #000;")
        layout.addWidget(self.tabla)

        btn_agregar.clicked.connect(self._agregar)
        btn_editar.clicked.connect(self._editar)
        btn_eliminar.clicked.connect(self._eliminar)
        btn_importar_excel.clicked.connect(self._importar_excel)

        self.cargar()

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
            QMessageBox.Yes | QMessageBox.No
        )
        if resp == QMessageBox.Yes:
            Partido.eliminar(pid)
            self.cargar()

    def _importar_excel(self):
        from views.dialogo_importar import DialogoImportarExcel

        dlg = DialogoImportarExcel(self)
        if dlg.exec():
            self.cargar()
