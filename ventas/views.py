from django.shortcuts import render, get_object_or_404, redirect
from .models import cliente, Productos, Venta, ProductoVenta, medio_pago
from .forms import AddProductoForm, EditProductoForm  # , UserRegisterForm
from django.contrib import messages
from django.views.generic import ListView
from django.http import JsonResponse, HttpResponse
from weasyprint.text.fonts import FontConfiguration
from django.template.loader import get_template
from weasyprint import HTML, CSS
from django.conf import settings
import os
import json
from django.http import JsonResponse
from datetime import time
from decimal import Decimal
import serial.tools.list_ports
from django.contrib.auth import login, authenticate
from django.contrib.auth import logout


def open_cash_register(request):
    if request.method == "POST":
        # # try:
        data = {}
        # # Cambia 'COM3' por el puerto correcto de tu caja registradora
        # port = "COM3"  # Para Windows
        # # port = '/dev/ttyUSB0'  # Para Linux
        # # port = '/dev/tty.usbmodemXXXX'  # Para Mac

        # # Configura el puerto serie
        # ser = serial.Serial(port, baudrate=9600, timeout=1)
        # ser.write(b"OPEN")  # Envía el comando para abrir la caja
        # ser.close()  # Cierra el puerto
        data["opened"] = True

        return JsonResponse(data, safe=False)
    #     except Exception as e:
    #         return JsonResponse({"opened": False, "error": str(e)})

    # return JsonResponse({"opened": False, "error": "Método no permitido."})


# Create your views here.
def ventas_view(request):
    ventas = Venta.objects.all().order_by(
        "-fecha_pedido"
    )  # Cambia "fecha_pedido" a "-fecha_pedido"
    num_ventas = len(ventas)
    context = {"num_ventas": num_ventas, "ventas": ventas}
    return render(request, "ventas.html", context=context)


def detalles_venta(request, numero_orden):
    # Busca la venta usando el número de orden
    venta = get_object_or_404(Venta, id=numero_orden)

    # Obtén los productos asociados a esta venta
    productos_venta = ProductoVenta.objects.filter(venta=venta)

    return render(
        request,
        "detalles_venta.html",
        {"venta": venta, "productos_venta": productos_venta},
    )


# def clientes_view(request):
#     clientes = cliente.objects.all()
#     form_customer = AddClienteForm()
#     form_customer_edit = EditClienteForm()
#     context = {
#         "clientes": clientes,
#         "form_customer": form_customer,
#         "form_customer_edit": form_customer_edit,
#     }
#     return render(request, "clientes.html", context=context)


# def clientes_add_view(request):
#     if request.POST:
#         form_customer = AddClienteForm(request.POST, request.FILES)
#         if form_customer.is_valid():
#             try:
#                 form_customer.save()
#             except:
#                 messages.error(request, "Error al agregar cliente")
#                 return redirect("clientes")
#     return redirect("clientes")


# def clientes_edit_view(request):
#     if request.POST:
#         customer = cliente.objects.get(pk=request.POST.get("id_personal_editar"))
#         form_edit_customer = EditClienteForm(
#             request.POST, request.FILES, instance=customer
#         )
#         if form_edit_customer.is_valid():
#             try:
#                 form_edit_customer.save()
#             except:
#                 messages.error(request, "Error al agregar cliente")
#                 return redirect("clientes")
#     return redirect("clientes")


# def clientes_delete_view(request):
#     if request.POST:
#         # print(request.POST)
#         customer = cliente.objects.get(pk=request.POST.get("id_personal_eliminar"))
#         customer.delete()
#     return redirect("clientes")


#################################  Sección para productos #################################


def productos_view(request):
    products = Productos.objects.filter(stock__gt=0)
    print(products)
    form_products = AddProductoForm()
    form_producto_edit = EditProductoForm()
    context = {
        "productos": products,
        "form_products": form_products,
        "form_producto_edit": form_producto_edit,
    }
    return render(request, "productos.html", context=context)


def productos_add_view(request):
    if request.POST:
        form_product = AddProductoForm(request.POST, request.FILES)
        if form_product.is_valid():
            try:
                form_product.save()
            except:
                messages.error(request, "Error al agregar el producto")
                return redirect("productos")
    return redirect("productos")


def productos_edit_view(request):
    print(request)
    if request.POST:
        print(request.POST)
        product = Productos.objects.get(pk=request.POST.get("id_producto_editar"))
        form_edit_product = EditProductoForm(
            request.POST, request.FILES, instance=product
        )
        if form_edit_product.is_valid():
            try:
                form_edit_product.save()
            except:
                messages.error(request, "Error al agregar el producto")
                return redirect("productos")
    return redirect("productos")


def producto_delete_view(request):
    if request.POST:
        # print(request.POST)
        product = Productos.objects.get(pk=request.POST.get("id_producto_eliminar"))
        product.delete()
    return redirect("productos")


################################# sección para ventas #########################################
class DecimalEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, Decimal):
            return float(obj)  # Convertir Decimal a float
        return super(DecimalEncoder, self).default(obj)


class new_sale_view(ListView):
    template_name = "new_sale.html"
    model = Venta

    def dispatch(self, request, *args, **kwargs):
        return super().dispatch(request, *args, **kwargs)

    def post(self, request, *args, **kwargs):
        data = {}
        try:
            query_dict = request.POST
            data = {key: value[0] for key, value in query_dict.lists()}
            if "verts" in data:
                data["verts"] = json.loads(data["verts"])
            if data["action"] == "save":
                total_efectivo = float(data.get("efectivo", 0) or 0)
                total_tarjeta = float(data.get("tarjeta", 0) or 0)
                total_transferencia = float(data.get("transferencia", 0) or 0)
                total_vales = float(data.get("vales", 0) or 0)
                total_otro = float(data.get("otro", 0) or 0)
                pago_total = (
                    total_efectivo
                    + total_tarjeta
                    + total_transferencia
                    + total_vales
                    + total_otro
                )

                datos = data["verts"]
                venta_total = float(datos["total"])
                cambio = pago_total - venta_total
                if cambio < 0:
                    data["error"] = "El pago es menor al total de la venta"
                    return JsonResponse(data, safe=False)
                # Crear instancia de medio_pago
                medio_pago_instance = medio_pago.objects.create(
                    pago_efectivo=total_efectivo,
                    pago_tarjeta=total_tarjeta,
                    pago_transferencia=total_transferencia,
                    pago_vales=total_vales,
                    pago_otro=total_otro,
                )
                # Crear instancia de Venta
                venta_instance = Venta.objects.create(
                    total=venta_total,
                    cambio=cambio,
                    tipo_pago=medio_pago_instance,
                    subtotal=venta_total,
                )

                # Procesar productos
                for producto_data in datos.get("products", []):
                    producto_id = producto_data["id"]
                    try:
                        producto_actual = Productos.objects.get(id=producto_id)
                    except Productos.DoesNotExist:
                        print(f"Producto con ID {producto_id} no encontrado.")
                        continue

                    cantidad = int(producto_data["cantidad"])
                    if producto_actual.stock >= cantidad:
                        producto_actual.stock -= cantidad
                        producto_actual.save()

                        # Crear instancia de ProductoVenta
                        ProductoVenta.objects.create(
                            venta=venta_instance,
                            producto=producto_actual,
                            cantidad=cantidad,
                        )
                        print("Se creó el producto")
                    else:
                        print(
                            f"No hay suficiente stock para el producto {producto_actual.nombre}."
                        )

                # Respuesta exitosa
                data["success"] = "Venta guardada exitosamente."
                data["cambio"] = cambio
                print(data)

        except Exception as e:
            data["error"] = str(e)

        return JsonResponse(data, safe=False)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Obtener los productos con stock disponible
        context["productos_lista"] = Productos.objects.filter(stock__gt=0)

        # Obtener todos los productos
        productos_ = Productos.objects.all()
        data = list(productos_.values())
        context["productos_json"] = json.dumps(
            data, cls=DecimalEncoder
        )  # Usar el encoder personalizado
        context["moneda"] = "$"
        return context


def export_pdf_view(request, id, iva):
    # print(id)
    template = get_template("ticket.html")
    # print(id)
    subtotal = 0
    iva_suma = 0

    venta = Venta.objects.get(pk=float(id))
    datos = ProductoVenta.objects.filter(egreso=venta)
    for i in datos:
        subtotal = subtotal + float(i.subtotal)
        iva_suma = iva_suma + float(i.iva)

    empresa = "Mi empresa S.A. De C.V"
    context = {
        "num_ticket": id,
        "iva": iva,
        "fecha": venta.fecha_pedido,
        # "cliente": venta.cliente.nombre,
        "items": datos,
        "total": venta.total,
        "empresa": empresa,
        # "comentarios": venta.comentarios,
        "subtotal": subtotal,
        "iva_suma": iva_suma,
    }
    html_template = template.render(context)
    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = "inline; ticket.pdf"
    css_url = os.path.join(
        settings.BASE_DIR, "index\static\index\css/bootstrap.min.css"
    )
    # HTML(string=html_template).write_pdf(target="ticket.pdf", stylesheets=[CSS(css_url)])

    font_config = FontConfiguration()
    HTML(string=html_template, base_url=request.build_absolute_uri()).write_pdf(
        target=response, font_config=font_config, stylesheets=[CSS(css_url)]
    )

    return response


################################# seccion para login #################################
# def register(request):
#     if request.method == "POST":
#         form = UserRegisterForm(request.POST)
#         if form.is_valid():
#             user = form.save()
#             user.role = form.cleaned_data.get("role")  # Asigna el rol
#             user.save()  # Guarda el usuario con el rol
#             username = form.cleaned_data.get("username")
#             password = form.cleaned_data.get("password1")
#             user = authenticate(username=username, password=password)
#             login(request, user)
#             return redirect("NewSale")  # Redirige a la página de inicio
#     else:
#         form = UserRegisterForm()
#     return render(request, "register.html", {"form": form})


def user_login(request):
    if request.method == "POST":
        username = request.POST["username"]
        password = request.POST["password"]
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect("NewSale")  # Redirige a la página de inicio
        else:
            messages.error(request, "Credenciales inválidas. Intenta de nuevo.")
    return render(request, "login.html")


def user_logout(request):
    logout(request)
    return redirect("login")
