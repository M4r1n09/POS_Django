import matplotlib

matplotlib.use("Agg")  # Usar un backend que no requiere GUI
import matplotlib.pyplot as plt
import numpy as np
import base64
from io import BytesIO
from datetime import datetime, timedelta
from django.db.models import Count, Sum
from django.db.models.functions import TruncWeek
from .models import Venta  # Asegúrate de que la ruta del modelo sea correcta


def obtener_grafico():
    buffer = BytesIO()
    plt.savefig(buffer, format="png")
    buffer.seek(0)
    image_png = buffer.getvalue()
    grafico = base64.b64encode(image_png)
    grafico = grafico.decode("utf-8")
    buffer.close()
    return grafico


def obtener_plot_dona(titles: dict, datas: dict):
    fig, ax = plt.subplots(figsize=(6, 3), subplot_kw=dict(aspect="equal"))

    wedges, texts = ax.pie(datas, wedgeprops=dict(width=0.5), startangle=-40)
    bbox_props = dict(boxstyle="square,pad=0.3", fc="w", ec="k", lw=0.72)
    kw = dict(arrowprops=dict(arrowstyle="-"), bbox=bbox_props, zorder=0, va="center")
    for i, p in enumerate(wedges):
        ang = (p.theta2 - p.theta1) / 2.0 + p.theta1
        y = np.sin(np.deg2rad(ang))
        x = np.cos(np.deg2rad(ang))
        horizontalalignment = {-1: "right", 1: "left"}[int(np.sign(x))]
        connectionstyle = f"angle,angleA=0,angleB={ang}"
        kw["arrowprops"].update({"connectionstyle": connectionstyle})
        ax.annotate(
            titles[i],
            xy=(x, y),
            xytext=(1.35 * np.sign(x), 1.4 * y),
            horizontalalignment=horizontalalignment,
            **kw,
        )
    ax.set_title("Matplotlib bakery: A donut")
    grafico = obtener_grafico()
    return grafico


def obtener_plot_pie(labels: list, sizes: list):
    if len(labels) != len(sizes):
        raise ValueError("Las listas 'labels' y 'sizes' deben tener la misma longitud.")
    explode = [0.1 if i == 1 else 0 for i in range(len(sizes))]
    fig, ax = plt.subplots()
    ax.pie(
        sizes,
        explode=explode,
        labels=labels,
        autopct="%1.1f%%",
        shadow=True,
        startangle=90,
    )
    ax.axis("equal")
    fig.patch.set_alpha(0)
    ax.set_facecolor((0, 0, 0, 0))
    plt.tight_layout()
    grafico = obtener_grafico()
    return grafico


def obtener_plot_barras_solidas():
    plt.style.use("_mpl-gallery")
    np.random.seed(1)
    x = 4 + np.random.normal(0, 1.5, 200)
    fig, ax = plt.subplots()
    ax.hist(x, bins=8, linewidth=0.5, edgecolor="white")
    ax.set(
        xlim=(0, 8), xticks=np.arange(1, 8), ylim=(0, 56), yticks=np.linspace(0, 56, 9)
    )
    grafico = obtener_grafico()
    return grafico


def obtener_plot_barras_color(elements: dict, counts: dict, titulo: str, y_label: str):
    # print(elements, counts)
    if len(elements) != len(counts):
        raise ValueError(
            "Las listas 'elements' y 'counts' deben tener la misma longitud."
        )
    bar_labels = [
        "red",
        "blue",
        "red",
        "orange",
    ]
    bar_colors = [
        "tab:red",
        "tab:blue",
        "tab:red",
        "tab:orange",
    ]
    fig, ax = plt.subplots()
    ax.bar(elements, counts, color=bar_colors[: len(elements)])
    ax.set_ylabel(y_label)
    ax.set_title(titulo)
    grafico = obtener_grafico()
    return grafico


class ReporteVentas:
    def __init__(self):
        self.ahora = datetime.now()
        self.inicio_del_dia = self.ahora.replace(
            hour=0, minute=0, second=0, microsecond=0
        )
        self.fin_del_dia = self.ahora.replace(
            hour=23, minute=59, second=59, microsecond=999999
        )

    def ventas_por_mes(self):
        # Obtener el primer día del mes actual
        inicio_del_mes = self.ahora.replace(
            day=1, hour=0, minute=0, second=0, microsecond=0
        )
        # Obtener el último día del mes actual
        fin_del_mes = (inicio_del_mes + timedelta(days=31)).replace(day=1) - timedelta(
            seconds=1
        )

        # Filtrar las ventas del mes actual
        ventas_mes = Venta.objects.filter(
            fecha_pedido__range=(inicio_del_mes, fin_del_mes)
        )

        # Agrupar las ventas por semana
        ventas_por_semana = (
            ventas_mes.annotate(semana=TruncWeek("fecha_pedido"))
            .values("semana")
            .annotate(total_ventas=Count("id"))
            .order_by("semana")
        )

        # Formatear la fecha de la semana
        resultado = []
        for venta in ventas_por_semana:
            semana_formateada = venta["semana"].strftime("%Y/%m/%d")
            resultado.append(
                {"semana": semana_formateada, "total_ventas": venta["total_ventas"]}
            )

        return resultado

    def ventas_hoy_count(self):
        ventas_hoy = Venta.objects.filter(
            fecha_pedido__range=(self.inicio_del_dia, self.fin_del_dia)
        )
        total_ventas_dia = ventas_hoy.count()
        return total_ventas_dia

    def ventas_hoy(self):
        ventas_dia = Venta.objects.filter(
            fecha_pedido__date=self.ahora.date()
        ).order_by("-fecha_pedido")
        return ventas_dia

    def suma_ventas_hoy(self):
        ventas_hoy = Venta.objects.filter(
            fecha_pedido__range=(self.inicio_del_dia, self.fin_del_dia)
        )
        suma_ventas_dia = ventas_hoy.aggregate(
            total_ventas=Sum("total")
        )  # Asegúrate de que 'total' sea el campo correcto
        suma_total_ventas_dia = (
            suma_ventas_dia["total_ventas"]
            if suma_ventas_dia["total_ventas"] is not None
            else 0
        )
        return suma_total_ventas_dia
