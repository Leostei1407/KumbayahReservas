import calendar
import datetime
import matplotlib.pyplot as plt
from modules.reservas import obtener_reservas

def mostrar_calendario(año, mes):
    cal = calendar.Calendar()
    dias = list(cal.itermonthdates(año, mes))

    reservas_db = obtener_reservas()
    reservas_dict = {datetime.date.fromisoformat(r[1]): r for r in reservas_db}

    colores = []
    etiquetas = []

    for dia in dias:
        reserva = reservas_dict.get(dia)
        if reserva:
            etiquetas.append(reserva[0])  # nombre
            estado_pago = reserva[2]
            if estado_pago == "completo":
                colores.append("green")
            elif estado_pago == "50%":
                colores.append("orange")
            else:
                colores.append("red")
        else:
            etiquetas.append("")
            colores.append("lightgrey")

    plt.figure(figsize=(10, 6))
    plt.title(f"Calendario {calendar.month_name[mes]} {año}")
    plt.scatter(dias, [1]*len(dias), c=colores, s=500)

    for i, txt in enumerate(etiquetas):
        if txt:
            plt.text(dias[i], 1, txt, ha="center", va="center", color="white", fontsize=8)

    plt.axis("off")
    plt.show()