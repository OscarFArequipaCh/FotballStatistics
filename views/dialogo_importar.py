from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QTableWidget, QTableWidgetItem, QHeaderView,
    QMessageBox, QFileDialog,
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor


class DialogoImportarExcel(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._filas = []
        self.setWindowTitle("📥 Importar Excel")
        self.setMinimumSize(1000, 600)
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)

        # File selector
        file_layout = QHBoxLayout()
        file_layout.addWidget(QLabel("Archivo:"))
        self.txt_ruta = QLineEdit()
        self.txt_ruta.setReadOnly(True)
        file_layout.addWidget(self.txt_ruta)
        btn_examinar = QPushButton("Examinar...")
        btn_examinar.clicked.connect(self._seleccionar_archivo)
        file_layout.addWidget(btn_examinar)
        layout.addLayout(file_layout)

        # Status
        self.lbl_status = QLabel("Selecciona un archivo Excel (.xlsx) para comenzar.")
        layout.addWidget(self.lbl_status)

        # Preview table
        self.tabla = QTableWidget()
        self.tabla.setEditTriggers(QTableWidget.NoEditTriggers)
        self.tabla.setSelectionBehavior(QTableWidget.SelectRows)
        layout.addWidget(self.tabla)

        # Buttons
        btn_layout = QHBoxLayout()
        self.btn_importar = QPushButton("Importar")
        self.btn_importar.setEnabled(False)
        self.btn_importar.clicked.connect(self._importar)
        btn_cancelar = QPushButton("Cancelar")
        btn_cancelar.clicked.connect(self.reject)
        btn_layout.addStretch()
        btn_layout.addWidget(self.btn_importar)
        btn_layout.addWidget(btn_cancelar)
        layout.addLayout(btn_layout)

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
            self.lbl_status.setText("El archivo está vacío o no se pudo leer.")
            self.btn_importar.setEnabled(False)
            self.tabla.setRowCount(0)
            return

        if filas[0]["nro"] == 0:
            self.lbl_status.setText(f"Error: {filas[0]['errores'][0]}")
            self.btn_importar.setEnabled(False)
            self.tabla.setRowCount(0)
            return

        self._filas = filas
        validas = [f for f in filas if f["valido"]]
        invalidas = [f for f in filas if not f["valido"]]

        self.lbl_status.setText(
            f"{len(filas)} filas leídas — {len(validas)} válidas, {len(invalidas)} con errores"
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
            for j, texto in enumerate(items):
                item = QTableWidgetItem(texto)
                item.setFlags(item.flags() & ~Qt.ItemIsEditable)
                self.tabla.setItem(i, j, item)

            color = QColor("#ffe0e0") if not f["valido"] else QColor("#e0ffe0")
            for j in range(self.tabla.columnCount()):
                self.tabla.item(i, j).setBackground(color)

        self.tabla.horizontalHeader().setSectionResizeMode(
            self.tabla.columnCount() - 1, QHeaderView.Stretch
        )
        self.tabla.resizeColumnsToContents()
        self.tabla.horizontalHeader().setSectionResizeMode(
            self.tabla.columnCount() - 1, QHeaderView.Stretch
        )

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
