import matplotlib

matplotlib.use("Agg")  # Usar un backend que no requiere GUI
import matplotlib.pyplot as plt
import numpy as np
import base64
from io import BytesIO
from datetime import datetime, timedelta
from django.db.models import Count, Sum
from django.db.models.functions import TruncWeek
from .models import (
    Venta,
    ProductoVenta,
    ProductoPorPieza,
    ProductoAGranel,
)  # Asegúrate de que la ruta del modelo sea correcta
from django.contrib.contenttypes.models import ContentType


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

    def _obtener_fechas_mes(self):
        inicio_del_mes = self.ahora.replace(
            day=1, hour=0, minute=0, second=0, microsecond=0
        )
        fin_del_mes = (inicio_del_mes + timedelta(days=31)).replace(day=1) - timedelta(
            seconds=1
        )
        return inicio_del_mes, fin_del_mes

    def _obtener_fechas_semana(self):
        inicio_de_la_semana = self.ahora - timedelta(days=self.ahora.weekday())
        inicio_de_la_semana = inicio_de_la_semana.replace(
            hour=0, minute=0, second=0, microsecond=0
        )
        fin_de_la_semana = inicio_de_la_semana + timedelta(
            days=6, hours=23, minutes=59, seconds=59
        )
        return inicio_de_la_semana, fin_de_la_semana

    def ventas_por_mes(self):
        inicio_del_mes, fin_del_mes = self._obtener_fechas_mes()
        total_ventas_mes = (
            Venta.objects.filter(
                fecha_pedido__range=(inicio_del_mes, fin_del_mes)
            ).aggregate(total=Sum("total"))["total"]
            or 0
        )
        return round(total_ventas_mes, 2)

    def ventas_por_semana(self):
        inicio_de_la_semana, fin_de_la_semana = self._obtener_fechas_semana()
        total_ventas = (
            Venta.objects.filter(
                fecha_pedido__range=(inicio_de_la_semana, fin_de_la_semana)
            ).aggregate(total=Sum("total"))["total"]
            or 0
        )
        return round(total_ventas, 2)

    def ventas_mes_por_semana(self):
        inicio_del_mes, fin_del_mes = self._obtener_fechas_mes()
        ventas_por_semana = (
            Venta.objects.filter(fecha_pedido__range=(inicio_del_mes, fin_del_mes))
            .annotate(semana=TruncWeek("fecha_pedido"))
            .values("semana")
            .annotate(total_ventas=Count("id"))
            .order_by("semana")
        )

        resultado = [
            {
                "semana": venta["semana"].strftime("%Y/%m/%d"),
                "total_ventas": venta["total_ventas"],
            }
            for venta in ventas_por_semana
        ]
        return resultado

    def ventas_hoy_count(self):
        return Venta.objects.filter(
            fecha_pedido__range=(self.inicio_del_dia, self.fin_del_dia)
        ).count()

    def ventas_hoy(self):
        return Venta.objects.filter(fecha_pedido__date=self.ahora.date()).order_by(
            "-fecha_pedido"
        )

    def suma_ventas_hoy(self):
        suma_ventas_dia = (
            Venta.objects.filter(
                fecha_pedido__range=(self.inicio_del_dia, self.fin_del_dia)
            ).aggregate(total=Sum("total"))["total"]
            or 0
        )
        return round(suma_ventas_dia, 2)

    def productos_mas_vendidos(self):
        """
        Devuelve una lista de diccionarios con productos y la suma total de sus cantidades vendidas,
        asegurando que cada producto aparezca solo una vez.
        """
        productos = []
        productos_agregados = (
            ProductoVenta.objects.values("content_type", "object_id")
            .annotate(cantidad_total=Sum("cantidad"))
            .order_by("-cantidad_total")[:5]
        )
        for item in productos_agregados:
            content_type = ContentType.objects.get(id=item["content_type"])
            producto = content_type.get_object_for_this_type(id=item["object_id"])
            productos.append(
                {
                    "producto": producto.nombre,
                    "cantidad": round(item["cantidad_total"], 2),
                }
            )
        return productos

    def alert_stock_pieza(self):
        productos_por_vencer = ProductoPorPieza.objects.filter(
            stock__gt=0, stock__lt=10
        ).order_by("-stock")[:5]
        productos_vencidos = ProductoPorPieza.objects.filter(stock=0)
        return productos_por_vencer, productos_vencidos

    def alert_stock_granel(self):
        productos_por_vencer = ProductoAGranel.objects.filter(
            stock__gt=0, stock__lt=10
        ).order_by("-stock")[:5]
        productos_vencidos = ProductoAGranel.objects.filter(stock=0)
        return productos_por_vencer, productos_vencidos
