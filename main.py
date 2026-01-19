from modules.database import inicializar_db
from modules.reservas import agregar_reserva
from modules.calendario import mostrar_calendario
import datetime

# Inicializar base de datos
inicializar_db()

# Ejemplo de reservas
agregar_reserva("Carlos Pérez", datetime.date(2026, 1, 20), "completo", "pago movil", "123456")
agregar_reserva("Ana Gómez", datetime.date(2026, 1, 22), "50%", "efectivo")
agregar_reserva("Luis Díaz", datetime.date(2026, 1, 25), "no pagado", "transferencia", "987654")

# Mostrar calendario
mostrar_calendario(2026, 1)