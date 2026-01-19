import sys
import sqlite3
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QCalendarWidget, QMessageBox,
    QVBoxLayout, QWidget, QDialog, QLabel, QLineEdit, QComboBox,
    QPushButton, QHBoxLayout, QListWidget
)
from PyQt5.QtGui import QTextCharFormat, QBrush, QColor
from PyQt5.QtCore import QDate, Qt

DB_FILE = "reservas.db"

# --- Base de datos ---
def conectar():
    conn = sqlite3.connect(DB_FILE)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS reservas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            fecha TEXT NOT NULL,
            estado_pago TEXT NOT NULL,
            metodo_pago TEXT NOT NULL,
            referencia TEXT NOT NULL
        )
    """)
    return conn

# --- Diálogo de reserva (crear/editar) ---
class ReservaDialog(QDialog):
    def __init__(self, fecha, parent=None, reserva_existente=None):
        super().__init__(parent)
        self.setWindowTitle("Reserva")
        self.fecha = fecha
        self.reserva_existente = reserva_existente

        layout = QVBoxLayout()

        # Nombre
        self.nombre = QLineEdit()
        self.nombre.setPlaceholderText("Nombre del cliente")
        layout.addWidget(QLabel("Nombre:"))
        layout.addWidget(self.nombre)

        # Estado de pago
        self.estado = QComboBox()
        self.estado.addItems(["completo", "50%", "no pagado"])
        layout.addWidget(QLabel("Estado de pago:"))
        layout.addWidget(self.estado)

        # Método de pago
        self.metodo = QComboBox()
        self.metodo.addItems(["efectivo", "pago movil", "transferencia"])
        layout.addWidget(QLabel("Método de pago:"))
        layout.addWidget(self.metodo)

        # Referencia
        self.referencia = QLineEdit()
        self.referencia.setPlaceholderText("Referencia (auto si efectivo; mínimo 6 dígitos en otros)")
        layout.addWidget(QLabel("Referencia:"))
        layout.addWidget(self.referencia)

        # Botones
        botones = QHBoxLayout()
        btn_guardar = QPushButton("Guardar")
        btn_guardar.clicked.connect(self.guardar)
        botones.addWidget(btn_guardar)

        btn_cancelar = QPushButton("Cancelar")
        btn_cancelar.clicked.connect(self.reject)
        botones.addWidget(btn_cancelar)

        layout.addLayout(botones)
        self.setLayout(layout)

        # Precargar si estamos editando
        if self.reserva_existente:
            self.setWindowTitle("Editar reserva")
            self.nombre.setText(self.reserva_existente["nombre"])
            self.estado.setCurrentText(self.reserva_existente["estado_pago"])
            self.metodo.setCurrentText(self.reserva_existente["metodo_pago"])
            self.referencia.setText(self.reserva_existente["referencia"])

    def guardar(self):
        nombre = self.nombre.text().strip()
        estado = self.estado.currentText()
        metodo = self.metodo.currentText()
        referencia = self.referencia.text().strip()

        if not nombre:
            QMessageBox.warning(self, "Error", "El nombre es obligatorio.")
            return

        # Referencia automática para efectivo si está vacía
        if metodo == "efectivo" and not referencia:
            conn = conectar()
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM reservas WHERE metodo_pago='efectivo'")
            count = cursor.fetchone()[0] + 1
            conn.close()
            referencia = f"E{count:03d}"  # E001, E002, ...

        # Validación mínima para otros métodos
        if metodo != "efectivo" and len(referencia) < 6:
            QMessageBox.warning(self, "Error", "La referencia debe tener al menos 6 dígitos.")
            return

        conn = conectar()
        cursor = conn.cursor()

        if self.reserva_existente:
            cursor.execute("""
                UPDATE reservas
                SET nombre=?, estado_pago=?, metodo_pago=?, referencia=?
                WHERE id=?
            """, (nombre, estado, metodo, referencia, self.reserva_existente["id"]))
        else:
            cursor.execute("""
                INSERT INTO reservas (nombre, fecha, estado_pago, metodo_pago, referencia)
                VALUES (?, ?, ?, ?, ?)
            """, (nombre, self.fecha.toString("yyyy-MM-dd"), estado, metodo, referencia))

        conn.commit()
        conn.close()

        QMessageBox.information(self, "Éxito", "Reserva guardada correctamente.")
        self.accept()

# --- Diálogo de lista del día (ver/editar/eliminar) ---
class ListaReservasDialog(QDialog):
    def __init__(self, fecha, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"Reservas del {fecha.toString('yyyy-MM-dd')}")
        self.fecha = fecha

        layout = QVBoxLayout()
        self.lista = QListWidget()
        layout.addWidget(self.lista)

        botones = QHBoxLayout()
        self.btn_nueva = QPushButton("Nueva")
        self.btn_editar = QPushButton("Editar")
        self.btn_eliminar = QPushButton("Eliminar")
        self.btn_cerrar = QPushButton("Cerrar")

        botones.addWidget(self.btn_nueva)
        botones.addWidget(self.btn_editar)
        botones.addWidget(self.btn_eliminar)
        botones.addWidget(self.btn_cerrar)

        layout.addLayout(botones)
        self.setLayout(layout)

        self.btn_nueva.clicked.connect(self.nueva_reserva)
        self.btn_editar.clicked.connect(self.editar_reserva)
        self.btn_eliminar.clicked.connect(self.eliminar_reserva)
        self.btn_cerrar.clicked.connect(self.reject)

        self.cargar_reservas()

    def cargar_reservas(self):
        self.lista.clear()
        conn = conectar()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id, nombre, estado_pago, metodo_pago, referencia
            FROM reservas
            WHERE fecha=?
            ORDER BY id ASC
        """, (self.fecha.toString("yyyy-MM-dd"),))
        self.reservas = [
            {"id": r[0], "nombre": r[1], "estado_pago": r[2], "metodo_pago": r[3], "referencia": r[4]}
            for r in cursor.fetchall()
        ]
        conn.close()

        for r in self.reservas:
            self.lista.addItem(f"{r['nombre']} — {r['estado_pago']} ({r['metodo_pago']}: {r['referencia']})")

    def obtener_seleccion(self):
        idx = self.lista.currentRow()
        if idx < 0:
            QMessageBox.warning(self, "Atención", "Selecciona una reserva de la lista.")
            return None
        return self.reservas[idx]

    def nueva_reserva(self):
        dlg = ReservaDialog(self.fecha, self)
        if dlg.exec_():
            self.cargar_reservas()
            self.parent().colorear_dias()

    def editar_reserva(self):
        r = self.obtener_seleccion()
        if not r:
            return
        dlg = ReservaDialog(self.fecha, self, reserva_existente=r)
        if dlg.exec_():
            self.cargar_reservas()
            self.parent().colorear_dias()

    def eliminar_reserva(self):
        r = self.obtener_seleccion()
        if not r:
            return
        resp = QMessageBox.question(self, "Confirmar", f"¿Eliminar la reserva de {r['nombre']}?")
        if resp == QMessageBox.Yes:
            conn = conectar()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM reservas WHERE id=?", (r["id"],))
            conn.commit()
            conn.close()
            self.cargar_reservas()
            self.parent().colorear_dias()

# --- Ventana principal ---
class VentanaPrincipal(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Calendario de Reservas Kumbayah")

        # Tamaño de la ventana principal (cómodo para 15.6")
        self.resize(1000, 700)

        # Centrar la ventana en la pantalla
        screen = QApplication.primaryScreen().geometry()
        x = (screen.width() - self.width()) // 2
        y = (screen.height() - self.height()) // 2
        self.move(x, y)

        # Crear calendario (más grande y centrado)
        self.calendario = QCalendarWidget()
        self.calendario.setFixedSize(800, 600)   # calendario grande y equilibrado
        self.calendario.clicked.connect(self.dia_seleccionado)

        # Layout principal
        layout = QVBoxLayout()
        layout.addWidget(self.calendario, alignment=Qt.AlignCenter)

        # Botón para ver reservas del mes
        btn_mes = QPushButton("Ver reservas del mes")
        btn_mes.clicked.connect(self.ver_reservas_mes)
        layout.addWidget(btn_mes, alignment=Qt.AlignCenter)

        contenedor = QWidget()
        contenedor.setLayout(layout)
        self.setCentralWidget(contenedor)

        self.colorear_dias()

    def colorear_dias(self):
        # Limpiar formatos previos
        self.calendario.setDateTextFormat(QDate(), QTextCharFormat())

        conn = conectar()
        cursor = conn.cursor()
        cursor.execute("SELECT fecha, estado_pago, nombre FROM reservas")
        datos = cursor.fetchall()
        conn.close()

        for fecha, estado, nombre in datos:
            qdate = QDate.fromString(fecha, "yyyy-MM-dd")
            formato = QTextCharFormat()
            if estado == "completo":
                formato.setBackground(QBrush(QColor("green")))
            elif estado == "50%":
                formato.setBackground(QBrush(QColor("orange")))
            else:
                formato.setBackground(QBrush(QColor("red")))
                formato.setForeground(QBrush(QColor("white")))

            # Mostrar nombre como tooltip al pasar el mouse
            formato.setToolTip(nombre)
            self.calendario.setDateTextFormat(qdate, formato)

    def dia_seleccionado(self, fecha):
        # Si hay reservas, mostrar lista; si no, abrir formulario directamente
        conn = conectar()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM reservas WHERE fecha=?", (fecha.toString("yyyy-MM-dd"),))
        count = cursor.fetchone()[0]
        conn.close()

        if count > 0:
            dlg = ListaReservasDialog(fecha, self)
            dlg.exec_()
        else:
            dlg = ReservaDialog(fecha, self)
            if dlg.exec_():
                self.colorear_dias()

    def ver_reservas_mes(self):
        # Tomar mes y año del día seleccionado
        mes = self.calendario.selectedDate().month()
        anio = self.calendario.selectedDate().year()

        conn = conectar()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT fecha, nombre, estado_pago, metodo_pago, referencia
            FROM reservas
            WHERE strftime('%m', fecha)=? AND strftime('%Y', fecha)=?
            ORDER BY fecha ASC, id ASC
        """, (f"{mes:02d}", str(anio)))
        reservas = cursor.fetchall()
        conn.close()

        if reservas:
            texto = "\n".join([f"{r[1]} — {r[0]} — {r[2]} ({r[3]}: {r[4]})" for r in reservas])
            QMessageBox.information(self, "Reservas del mes", texto)
        else:
            QMessageBox.information(self, "Reservas del mes", "No hay reservas registradas este mes.")

# --- Arranque ---
if __name__ == "__main__":
    app = QApplication(sys.argv)
    ventana = VentanaPrincipal()
    ventana.show()
    sys.exit(app.exec_())