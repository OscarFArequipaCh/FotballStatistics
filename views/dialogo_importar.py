from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QFileDialog, QHBoxLayout, QHeaderView, QLabel, QLineEdit,
    QMessageBox, QPushButton, QTableWidget, QTableWidgetItem, QVBoxLayout,
    QDialog,
)

from views.theme import COLORS, standard_icon


class DialogoImportarExcel(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._filas = []
        self.setObjectName("ImportDialog")
        self.setWindowTitle("Importar Excel")
        self.setMinimumSize(1000, 600)
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(10)

        file_layout = QHBoxLayout()
        file_layout.setSpacing(8)
        file_layout.addWidget(QLabel("Archivo:"))
        self.txt_ruta = QLineEdit()
        self.txt_ruta.setObjectName("FilePath")
        self.txt_ruta.setReadOnly(True)
        file_layout.addWidget(self.txt_ruta)

        btn_examinar = QPushButton("Examinar...")
        btn_examinar.setProperty("variant", "secondary")
        btn_examinar.setIcon(standard_icon("SP_DialogOpenButton"))
        btn_examinar.setIconSize(QSize(16, 16))
        btn_examinar.clicked.connect(self._seleccionar_archivo)
        file_layout.addWidget(btn_examinar)
        layout.addLayout(file_layout)

        self.lbl_status = QLabel("Selecciona un archivo Excel (.xlsx) para comenzar.")
        self.lbl_status.setObjectName("ImportStatus")
        self.lbl_status.setProperty("status", "idle")
        layout.addWidget(self.lbl_status)

        self.tabla = QTableWidget()
        self.tabla.setObjectName("DataTable")
        self.tabla.setEditTriggers(QTableWidget.NoEditTriggers)
        self.tabla.setSelectionBehavior(QTableWidget.SelectRows)
        self.tabla.verticalHeader().setVisible(False)
        self.tabla.setAlternatingRowColors(False)
        layout.addWidget(self.tabla)

        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(8)
        self.btn_importar = QPushButton("Importar")
        self.btn_importar.setProperty("variant", "primary")
        self.btn_importar.setIcon(standard_icon("SP_DialogApplyButton"))
        self.btn_importar.setIconSize(QSize(16, 16))
        self.btn_importar.setEnabled(False)
        self.btn_importar.clicked.connect(self._importar)

        btn_cancelar = QPushButton("Cancelar")
        btn_cancelar.setProperty("variant", "secondary")
        btn_cancelar.setIcon(standard_icon("SP_DialogCancelButton"))
        btn_cancelar.setIconSize(QSize(16, 16))
        btn_cancelar.clicked.connect(self.reject)

        btn_layout.addStretch()
        btn_layout.addWidget(self.btn_importar)
        btn_layout.addWidget(btn_cancelar)
        layout.addLayout(btn_layout)

    def _set_status(self, text, status):
        self.lbl_status.setText(text)
        self.lbl_status.setProperty("status", status)
        self.lbl_status.style().unpolish(self.lbl_status)
        self.lbl_status.style().polish(self.lbl_status)

    def _seleccionar_archivo(self):
        ruta, _ = QFileDialog.getOpenFileName(
            self, "Seleccionar archivo Excel", "",
            "Archivos Excel (*.xlsx *.xls)",
        )
        if not ruta:
            return
        self.txt_ruta.setText(ruta)
        self._cargar_preview(ruta)

    def _cargar_preview(self, ruta):
        from models.partido import Partido

        resultado = Partido.leer_excel(ruta)
        filas = resultado["filas"]

        if not filas:
            self._set_status("El archivo está vacío o no se pudo leer.", "error")
            self.btn_importar.setEnabled(False)
            self.tabla.setRowCount(0)
            return

        if filas[0]["nro"] == 0:
            self._set_status(f"Error: {filas[0]['errores'][0]}", "error")
            self.btn_importar.setEnabled(False)
            self.tabla.setRowCount(0)
            return

        self._filas = filas
        validas = [f for f in filas if f["valido"]]
        invalidas = [f for f in filas if not f["valido"]]

        self._set_status(
            f"{len(filas)} filas leídas — {len(validas)} válidas, {len(invalidas)} con errores",
            "ok" if validas else "error",
        )
        self.btn_importar.setEnabled(len(validas) > 0)
        self.btn_importar.setText(f"Importar {len(validas)} partido(s)")

        headers = [
            "#", "Liga", "Local", "Visitante", "Fecha",
            "Gol.L", "Gol.V", "Cor.L", "Cor.V",
            "Tar.L", "Tar.V", "Fal.L", "Fal.V",
            "GX.L", "GX.V", "Errores",
        ]
        self.tabla.setColumnCount(len(headers))
        self.tabla.setHorizontalHeaderLabels(headers)
        self.tabla.setRowCount(len(filas))

        centered_columns = (0, 5, 6, 7, 8, 9, 10, 11, 12, 13)
        for i, f in enumerate(filas):
            items = [
                str(f["nro"]),
                f["liga"],
                f["local"],
                f["visitante"],
                f["fecha"],
                str(f.get("goles_local", "")),
                str(f.get("goles_visitante", "")),
                str(f.get("corners_local", "")),
                str(f.get("corners_visitante", "")),
                str(f.get("tarjetas_local", "")),
                str(f.get("tarjetas_visitante", "")),
                str(f.get("faltas_local", "")),
                str(f.get("faltas_visitante", "")),
                str(f.get("gx_local", "")),
                str(f.get("gx_visitante", "")),
                "; ".join(f["errores"]),
            ]
            background = QColor(COLORS["danger_dark"] if not f["valido"] else COLORS["success_dark"])
            for j, texto in enumerate(items):
                item = QTableWidgetItem(texto)
                item.setFlags(item.flags() & ~Qt.ItemIsEditable)
                if j in centered_columns:
                    item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                item.setBackground(background)
                self.tabla.setItem(i, j, item)

        header = self.tabla.horizontalHeader()
        header.setStretchLastSection(False)
        header.setMinimumSectionSize(60)
        for col in range(len(headers) - 1):
            header.setSectionResizeMode(col, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(len(headers) - 1, QHeaderView.Stretch)
        self.tabla.resizeColumnsToContents()

    def _importar(self):
        from models.partido import Partido

        validas = [f for f in self._filas if f["valido"]]
        if not validas:
            return

        self.btn_importar.setEnabled(False)
        self.btn_importar.setText("Importando...")

        importados, errores = Partido.importar_filas(validas)

        msg = f"Se importaron {importados} partido(s) correctamente."
        if errores:
            msg += f"\n\n{len(errores)} fila(s) fallaron:\n"
            for e in errores:
                msg += f"\n- Fila {e['fila']}: {e['mensaje']}"

        QMessageBox.information(self, "Resultado de importación", msg)
        self.accept()
