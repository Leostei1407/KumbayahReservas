from modules.database import conectar
import datetime

codigo_efectivo = 1

def agregar_reserva(nombre, fecha, estado_pago, metodo_pago, referencia=None):
    global codigo_efectivo
    if metodo_pago in ["pago movil", "transferencia"]:
        if referencia is None or len(str(referencia)) < 6:
            raise ValueError("Referencia inválida: mínimo 6 dígitos.")
    elif metodo_pago == "efectivo":
        referencia = f"E{codigo_efectivo:02d}"
        codigo_efectivo += 1

    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("""
    INSERT INTO reservas (nombre, fecha, estado_pago, metodo_pago, referencia)
    VALUES (?, ?, ?, ?, ?)
    """, (nombre, fecha.isoformat(), estado_pago, metodo_pago, referencia))
    conn.commit()
    conn.close()

def obtener_reservas():
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT nombre, fecha, estado_pago FROM reservas")
    datos = cursor.fetchall()
    conn.close()
    return datos