import sqlite3

DB_NAME = "reservas.db"

def conectar():
    return sqlite3.connect(DB_NAME)

def inicializar_db():
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS reservas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        fecha TEXT NOT NULL,
        estado_pago TEXT NOT NULL,
        metodo_pago TEXT NOT NULL,
        referencia TEXT NOT NULL
    )
    """)
    conn.commit()
    conn.close()