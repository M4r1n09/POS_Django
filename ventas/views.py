import json
import os
from datetime import datetime, timedelta
from itertools import chain

import pytz
import serial
from decimal import Decimal, InvalidOperation

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.contenttypes.models import ContentType
from django.db import transaction
from django.db.models import Prefetch, Q, Sum
from django.http import JsonResponse, HttpResponse
from django.shortcuts import render, get_object_or_404, redirect
from django.template.loader import get_template
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.csrf import csrf_exempt
from django.views.generic import ListView

from weasyprint import HTML, CSS
from weasyprint.text.fonts import FontConfiguration

from .decorators import user_is_not_employee, login_required
from .forms import (
    CategoriaForm,
    MarcaForm,
    ProductoAGranelForm,
    ProductoPorPiezaForm,
    SubcategoriaForm,
    UserRegisterForm,
)
from .models import (
    Caja,
    Categoria,
    CustomUser ,
    Marca,
    Movimientos,
    ProductoAGranel,
    ProductoPorPieza,
    ProductoVenta,
    Subcategoria,
    Venta,
    medio_pago,
)
from ventas.utils import (
    ReporteVentas,
    obtener_plot_barras_color,
    obtener_plot_barras_solidas,
    obtener_plot_pie,
)

from django.views.decorators.http import require_http_methods


################################# Funciones para VENTAS ####################################

def open_cash_register(request):
    if request.method != "POST":
        return JsonResponse({"opened": False, "error": "Método no permitido."})
    
    port = settings.PORT_CASH_REGISTER
    try:
        with serial.Serial(port, baudrate=9600, timeout=1) as ser:
            ser.write(b"OPEN")
        return JsonResponse({"opened": True})
    except serial.SerialException as err:
        return JsonResponse({"opened": False, "error": f"Error de puerto serie: {err}"})
    except Exception as e:
        return JsonResponse({"opened": False, "error": str(e)})


def prueba_cash(request):
    return render(request, "caja/cash_register.html")


@user_is_not_employee
def ventas_view(request):
    zona_horaria_mexico = pytz.timezone("America/Mexico_City")
    ahora = datetime.now(zona_horaria_mexico)
    filtro = request.GET.get("filtro", "dia")

    if filtro == "semana":
        inicio_semana = ahora - timedelta(days=ahora.weekday())
        fin_semana = inicio_semana + timedelta(days=6)
        ventas = Venta.objects.filter(fecha_pedido__range=(inicio_semana, fin_semana)).order_by("-fecha_pedido")
    else:
        ventas = Venta.objects.filter(fecha_pedido__date=ahora.date()).order_by("-fecha_pedido")

    context = {
        "num_ventas": ventas.count(),
        "ventas": ventas,
    }
    return render(request, "ventas/ventas.html", context=context)


@user_is_not_employee
def DetallesVenta(request, numero_orden):
    venta = get_object_or_404(Venta, id=numero_orden)
    productos_venta = ProductoVenta.objects.filter(venta=venta)
    return render(request, "ventas/detalles_venta.html", {"venta": venta, "productos_venta": productos_venta})


class DecimalEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, Decimal):
            return float(obj)
        if isinstance(obj, datetime):
            return obj.isoformat()
        return super().default(obj)


class NuevaVentaView(ListView):
    template_name = "ventas/ventas_nueva.html"
    model = Venta

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect("login")
        caja = Caja.objects.filter(
            fecha_apertura__date=_today(),
            usuario=request.user,
            activa=True,
        ).first()
        if not caja:
            messages.error(request, "No hay caja abierta para hoy. Por favor, apertúrela antes de realizar una venta.")
            return redirect("caja_apertura")
        # Aquí se podrían reactivar las validaciones sobre caja abierta
        return super().dispatch(request, *args, **kwargs)

    def post(self, request, *args, **kwargs):
        response_data = {}
        try:
            data = self.extract_post_data(request.POST)

            if "verts" in data:
                data["verts"] = json.loads(data["verts"])

            if data.get("action") == "save":
                response_data = self.handle_sale(data, request.user)
        except ValueError as e:
            response_data["error"] = str(e)
        except Exception:
            response_data["error"] = "Ocurrió un error inesperado."
        return JsonResponse(response_data, safe=False)

    def extract_post_data(self, query_dict):
        """Extrae y convierte los datos del POST a un diccionario."""
        return {key: value[0] for key, value in query_dict.lists()}

    def safe_decimal(self, value):
        """Convierte un valor a Decimal de manera segura."""
        try:
            return Decimal(value)
        except (ValueError, InvalidOperation, TypeError):
            return Decimal(0)

    @transaction.atomic
    def handle_sale(self, data, usuario):
        total_efectivo = self.safe_decimal(data.get("efectivo"))
        total_tarjeta = self.safe_decimal(data.get("tarjeta"))
        total_transferencia = self.safe_decimal(data.get("transferencia"))
        total_vales = self.safe_decimal(data.get("vales"))
        total_otro = self.safe_decimal(data.get("otro"))

        pago_total = total_efectivo + total_tarjeta + total_transferencia + total_vales + total_otro

        datos = data.get("verts", {})
        venta_total = self.safe_decimal(datos.get("total"))
        cambio = pago_total - venta_total

        if cambio < 0:
            return {"error": "El pago es menor al total de la venta"}

        # Validar stock de todos los productos antes de guardar venta
        for producto in datos.get("products", []):
            producto_obj = None
            cantidad = self.safe_decimal(producto.get("cantidad"))
            product_id = producto.get("id")
            tipo = producto.get("tipo")

            if tipo == "Pieza":
                producto_obj = get_object_or_404(ProductoPorPieza, pk=product_id)
            elif tipo == "Granel":
                producto_obj = get_object_or_404(ProductoAGranel, pk=product_id)

            if producto_obj and producto_obj.stock < cantidad:
                return {"error": f"No hay suficiente stock de {producto_obj.nombre} para la venta."}

        medio_pago_instance = medio_pago.objects.create(
            pago_efectivo=total_efectivo,
            pago_tarjeta=total_tarjeta,
            pago_transferencia=total_transferencia,
            pago_vales=total_vales,
            pago_otro=total_otro,
        )

        venta_instance = Venta.objects.create(
            total=venta_total,
            cambio=cambio,
            tipo_pago=medio_pago_instance,
            subtotal=venta_total,
        )

        self.process_products(datos.get("products", []), venta_instance)

        # Sin try/except local: si esto falla, la excepcion sube al caller y
        # @transaction.atomic revierte medio_pago, Venta y el stock descontado.
        Movimientos.objects.create(
            total_pago=pago_total,
            total_efectivo=total_efectivo,
            cambio=cambio,
            usuario=usuario,
        )
        return {
            "success": "Venta guardada exitosamente.",
            "cambio": round(cambio, 2),
        }

    def process_products(self, products_data, venta_instance):
        """Procesa los productos de la venta."""
        for producto_data in products_data:
            product_id = producto_data.get("id")
            tipo = producto_data.get("tipo")
            cantidad = self.safe_decimal(producto_data.get("cantidad"))

            if tipo == "Pieza":
                producto_actual = get_object_or_404(ProductoPorPieza, pk=product_id)
                if producto_actual.stock >= cantidad:
                    producto_actual.stock -= cantidad
                    producto_actual.save()
                    ProductoVenta.objects.create(
                        venta=venta_instance,
                        content_type=ContentType.objects.get_for_model(ProductoPorPieza),
                        object_id=producto_actual.id,
                        producto=producto_actual,
                        cantidad=cantidad,
                    )
            elif tipo == "Granel":
                producto_actual = get_object_or_404(ProductoAGranel, pk=product_id)
                if producto_actual.stock >= cantidad:
                    producto_actual.stock -= cantidad
                    producto_actual.save()
                    ProductoVenta.objects.create(
                        venta=venta_instance,
                        content_type=ContentType.objects.get_for_model(ProductoAGranel),
                        object_id=producto_actual.id,
                        producto=producto_actual,
                        cantidad=cantidad,
                    )
        return True

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        productos_por_pieza = list(
            ProductoPorPieza.objects.filter(stock__gt=0).select_related(
                "categoria", "subcategoria", "marca"
            )
        )
        productos_a_granel = list(
            ProductoAGranel.objects.filter(stock__gt=0).select_related(
                "categoria", "subcategoria", "marca"
            )
        )

        context["total_productos"] = list(chain(productos_por_pieza, productos_a_granel))
        context["productos_granel"] = [producto.to_dict() for producto in productos_a_granel]
        context["productos_pieza"] = [producto.to_dict() for producto in productos_por_pieza]
        context["moneda"] = "$"

        return context




#################################  Sección para productos #################################

@user_is_not_employee
def productos_view(request):
    # Obtener todos los productos por pieza y a granel
    context = {
        "productos_por_pieza": ProductoPorPieza.objects.all(),
        "productos_a_granel": ProductoAGranel.objects.all(),
        "form_producto_por_pieza": ProductoPorPiezaForm(),
        "form_producto_a_granel": ProductoAGranelForm(),
        "categorias": Categoria.objects.all(),
        "subcategorias": Subcategoria.objects.all(),
    }
    return render(request, "inventarios/productos.html", context=context)


@user_is_not_employee
def AgregarProductoPiezaView(request):
    if request.method == "POST":
        form = ProductoPorPiezaForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Producto por pieza agregado con éxito.")
        return redirect("productos")
    return redirect("productos")


@login_required
@require_http_methods(["POST"])
def ActualizarStockView(request):
    try:
        data = json.loads(request.body)
        producto_id = data.get('producto_id')
        tipo_producto = data.get('tipo_producto')
        stock_final = float(data.get('stock_final', 0))

        if not producto_id or not tipo_producto or stock_final < 0:
            return JsonResponse({'success': False, 'error': 'Datos incompletos o stock negativo'})

        # Actualizar stock según el tipo de producto
        if tipo_producto == 'pieza':
            producto = get_object_or_404(ProductoPorPieza, id=producto_id)
        elif tipo_producto == 'granel':
            producto = get_object_or_404(ProductoAGranel, id=producto_id)
        else:
            return JsonResponse({'success': False, 'error': 'Tipo de producto inválido'})

        producto.stock = stock_final
        producto.save()

        return JsonResponse({
            'success': True,
            'message': 'Stock actualizado correctamente',
            'nuevo_stock': stock_final,
            'producto_nombre': producto.nombre
        })

    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})


def buscar_producto(codigo_barras=None, nombre_producto=None, tipo=None):
    """Busca un producto por código de barras o nombre."""
    if tipo == "pieza":
        if codigo_barras:
            return ProductoPorPieza.objects.filter(codigo_barras=codigo_barras), tipo
        elif nombre_producto:
            productos = ProductoPorPieza.objects.filter(nombre__icontains=nombre_producto)
            return productos, tipo if productos.exists() else None

    elif tipo == "granel":
        if codigo_barras:
            return ProductoAGranel.objects.filter(codigo_barras=codigo_barras), tipo
        elif nombre_producto:
            productos = ProductoAGranel.objects.filter(nombre__icontains=nombre_producto)
            return productos, tipo if productos.exists() else None

    else:
        if codigo_barras:
            producto_pieza = ProductoPorPieza.objects.filter(codigo_barras=codigo_barras)
            if producto_pieza:
                return producto_pieza, "pieza"
            producto_granel = ProductoAGranel.objects.filter(codigo_barras=codigo_barras)
            if producto_granel:
                return producto_granel, "granel"
        elif nombre_producto:
            producto_granel = ProductoAGranel.objects.filter(nombre__icontains=nombre_producto)
            if producto_granel.exists():
                return producto_granel, "granel" if producto_granel.count() == 1 else "multiple"
            
            producto_pieza = ProductoPorPieza.objects.filter(nombre__icontains=nombre_producto)
            if producto_pieza.exists():
                return producto_pieza, "pieza" if producto_pieza.count() == 1 else "multiple"

    return None, None


def SearchProduct(request):
    """Busca un producto por su código de barras o nombre."""
    response = {"encontrado": False}

    if request.method == 'POST':
        data = json.loads(request.body)
        # Extraer tipo de búsqueda y término
        tipo_busqueda = data.get("tipo_busqueda")
        metodo_busqueda = data.get("metodo_busqueda")
        termino_busqueda = data.get("termino_busqueda")

        # Determinar el código de barras y el nombre del producto
        barcode = termino_busqueda if metodo_busqueda == "codigo" else None
        name_product = termino_busqueda if metodo_busqueda == "nombre" else None

        # Buscar el producto
        productos, tipo = buscar_producto(codigo_barras=barcode, nombre_producto=name_product, tipo=tipo_busqueda)

        if productos:
            response["encontrado"] = True
            response["productos"] = []
            for producto in productos:
                response["productos"].append(
                    {
                "id": producto.id,
                "codigo_barras": producto.codigo_barras,
                "nombre": producto.nombre,
                "precio": str(producto.precio_por_kilogramo) if tipo == "granel" else str(producto.precio),
                "stock": producto.stock,
                "categoria": producto.categoria.nombre,
                "tipo": tipo,
                    }
                )
        else:
            response["mensaje"] = "Producto no encontrado en el sistema."

    return JsonResponse(response)



@user_is_not_employee
def AgregarProductoGranel(request):
    if request.method == "POST":
        form = ProductoAGranelForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Producto a granel agregado con éxito.")
        return redirect("productos")
    return redirect("productos")


@user_is_not_employee
def EditarProductoGranel(request, producto_id):
    producto = get_object_or_404(ProductoAGranel, id=producto_id)
    if request.method == "POST":
        form = ProductoAGranelForm(request.POST, instance=producto)
        if form.is_valid():
            form.save()
            messages.success(request, "Producto a granel editado con éxito.")
        return redirect("productos")
    return redirect("productos")


@user_is_not_employee
@csrf_exempt  # Solo si estás usando el método POST sin CSRF
def BorrarProductoview(request):
    if request.method == "POST":
        data = json.loads(request.body)
        product_id = data.get("id_producto_eliminar")
        tipo_producto = data.get("tipo_producto")

        if tipo_producto == "pieza":
            product = get_object_or_404(ProductoPorPieza, pk=product_id)
        elif tipo_producto == "granel":
            product = get_object_or_404(ProductoAGranel, pk=product_id)
        else:
            return JsonResponse({"error": "Tipo de producto no válido."}, status=400)

        try:
            product.delete()
            return JsonResponse({"message": "Producto eliminado exitosamente."}, status=204)
        except Exception as e:
            return JsonResponse({"error": f"Error al eliminar el producto: {str(e)}"}, status=500)

    return JsonResponse({"error": "Método no permitido."}, status=405)

################################# sección para ticket #########################################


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


################################# seccion para login, logout y register #################################

def index(request):
    return redirect("login")


def user_login(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    next_url = request.POST.get("next") or request.GET.get("next", "")
    username = ""

    if request.method == "POST":
        username = request.POST.get("username", "")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)

        if user:
            login(request, user)
            if next_url and url_has_allowed_host_and_scheme(
                next_url,
                allowed_hosts={request.get_host()},
                require_https=request.is_secure(),
            ):
                return redirect(next_url)
            return redirect("dashboard")
        messages.error(request, "Credenciales inválidas. Intenta de nuevo.")

    return render(
        request,
        "autorizacion/login.html",
        {"next": next_url, "username": username},
    )


def user_logout(request): 
    today = _today()
    caja = Caja.objects.filter(fecha_apertura__date=today, usuario=request.user, activa=True).first()
    if caja:
        return redirect("caja_corte")
    
    logout(request)
    return redirect("login")

def _today():
    mexico_tz = pytz.timezone(settings.TIME_ZONE)
    today = datetime.now(mexico_tz).date()
    return today


@user_is_not_employee
def register(request):
    form = UserRegisterForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        user = form.save(commit=False)
        user.role = form.cleaned_data.get("role")
        user.save()

        # Si ya hay una sesion abierta (un Manager creando a otro usuario),
        # no se cambia la sesion: iniciar sesion como el nuevo usuario
        # sacaria al Manager de su propia cuenta.
        if request.user.is_authenticated:
            messages.success(request, f"Usuario {user.username} creado con rol {user.role}.")
            return redirect("Usuarios")

        username = form.cleaned_data.get("username")
        password = form.cleaned_data.get("password1")
        user = authenticate(username=username, password=password)

        if user:
            login(request, user)
            return redirect("NuevaVenta")
        messages.error(request, "Error al autenticar el usuario después del registro.")

    return render(request, "autorizacion/register.html", {"form": form})


################################# seccion para dashboard #################################

def is_authenticated_user(request):
    if not request.user.is_authenticated:
        return redirect("login")
    return None


def dashboard(request):
    auth_redirect = is_authenticated_user(request)
    if auth_redirect:
        return auth_redirect

    if request.user.role not in ["Administrador", "Manager"] and not (request.user.is_staff or request.user.is_superuser):
        today = timezone.now().date()
        caja = Caja.objects.filter(fecha_apertura__date=today, usuario=request.user, fecha_cierre=None).first()
        return redirect("NuevaVenta") if caja else redirect("caja_apertura")

    # Mismo criterio que la pantalla de Usuarios: los superusuarios no cuentan.
    empleados_count = CustomUser.objects.filter(
        role="Empleado", is_superuser=False
    ).count()
    staff_count = CustomUser.objects.filter(
        role__in=["Administrador", "Staff", "Manager"], is_superuser=False
    ).count()
    
    total_productos = ProductoPorPieza.objects.count() + ProductoAGranel.objects.count()

    # Sección para ventas
    resumen_ventas = ReporteVentas()

    context = {
        "sales_count": resumen_ventas.ventas_hoy_count(),
        "products_count": total_productos,
        "employes_count": empleados_count + staff_count,
        "user": request.user,
    }
    return render(request, "dashboard/dashboard.html", context)


@user_is_not_employee
def usuarios(request):
    auth_redirect = is_authenticated_user(request)
    if auth_redirect:
        return auth_redirect

    # Los superusuarios no se listan: son cuentas tecnicas de administracion
    # y no deben poder editarse ni borrarse desde esta pantalla.
    empleados_list = CustomUser.objects.filter(role="Empleado", is_superuser=False)
    staff_list = CustomUser.objects.filter(role="Manager", is_superuser=False)
    
    form = UserRegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save(commit=False)
        user.role = form.cleaned_data.get("role")
        user.save()
        
        username = form.cleaned_data.get("username")
        password = form.cleaned_data.get("password1")
        user = authenticate(username=username, password=password)
        if user:
            return redirect("Usuarios")

    return render(request, "dashboard/empleados.html", {
        "empleados": empleados_list,
        "staff": staff_list,
        "form": form,
    })

@user_is_not_employee
def eliminar_usuario(request):
    if request.method == "POST":
        user_id = request.POST.get("user_id")
        try:
            user = CustomUser.objects.get(id=user_id)
            if user.is_superuser:
                messages.error(request, "No se puede eliminar un superusuario.")
            else:
                user.delete()
                messages.success(request, "Usuario eliminado con éxito.")
        except CustomUser.DoesNotExist:
            messages.error(request, "Usuario no encontrado.")
    return redirect("Usuarios")

@user_is_not_employee
def informes(request):
    auth_redirect = is_authenticated_user(request)
    if auth_redirect:
        return auth_redirect

    resumen_ventas = ReporteVentas()
    # ventas_mes_por_semana() devuelve [] si no hay ventas en el mes.
    # zip(*[]) no produce nada y el desempaquetado en dos variables falla
    # con "not enough values to unpack (expected 2, got 0)".
    ventas_semana = resumen_ventas.ventas_mes_por_semana()
    if ventas_semana:
        titulos, valores = zip(
            *[(i["semana"], i["total_ventas"]) for i in ventas_semana]
        )
    else:
        titulos, valores = (), ()

    chart_pie = obtener_plot_pie(labels=titulos, sizes=valores)
    chart_barras = obtener_plot_barras_color(
        elements=titulos,
        counts=valores,
        titulo="Ventas del mes por semana",
        y_label="Cantidad de Ventas",
    )

    productos_por_vencer_pieza, productos_vencidos_pieza = resumen_ventas.alert_stock_pieza()
    productos_por_vencer_granel, productos_vencidos_granel = resumen_ventas.alert_stock_granel()

    context = {
        "current_datetime": timezone.now().date(),
        "sales_count": resumen_ventas.ventas_hoy_count(),
        "sales_count_day": resumen_ventas.suma_ventas_hoy(),
        "sales_count_week": resumen_ventas.ventas_por_semana(),
        "sales_count_month": resumen_ventas.ventas_por_mes(),
        "chart_pie": chart_pie,
        "chart_barras": chart_barras,
        "best_selling_products": resumen_ventas.productos_mas_vendidos(),
        "low_inventory_products_pieza": productos_por_vencer_pieza,
        "expired_products_pieza": productos_vencidos_pieza,
        "low_inventory_products_granel": productos_por_vencer_granel,
        "expired_products_granel": productos_vencidos_granel,
    }
    return render(request, "dashboard/reportes.html", context)


@user_is_not_employee
def proveedores(request):
    context = {
        "marcas": Marca.objects.all(),
        "categorias": Categoria.objects.all(),
        "subcategorias": Subcategoria.objects.all(),
        "formulario_marca": MarcaForm(),
        "formulario_categoria": CategoriaForm(),
        "formulario_subcategoria": SubcategoriaForm(),
    }
    return render(request, "dashboard/proveedores.html", context)


@user_is_not_employee
def funciones(request):
    if request.method == "POST":
        tipo_solicitud = request.POST.get("tipo_solicitud")
        nombre = request.POST.get("nombre")

        modelos = {
            "Marca": Marca,
            "Categoria": Categoria,
            "Subcategoria": Subcategoria,
        }

        if tipo_solicitud not in modelos:
            return JsonResponse({"error": f"Tipo de solicitud '{tipo_solicitud}' no válido"})

        modelo = modelos[tipo_solicitud]

        if modelo.objects.filter(nombre=nombre).exists():
            return JsonResponse({"error": f"Ya existe una {tipo_solicitud.lower()} con nombre {nombre}"})

        try:
            modelo.objects.create(nombre=nombre)
            return JsonResponse({"success": f"Se creó la {tipo_solicitud.lower()} con nombre {nombre}"})
        except Exception as e:
            return JsonResponse({"error": f"Error al crear {tipo_solicitud.lower()}: {str(e)}"})

    return JsonResponse({"error": "Método no permitido"}, status=405)

################################# seccion para Acciones de empleados #################################

@login_required
def apertura_caja(request):
    if request.method == "POST":
        accion = request.POST.get("action")
        if accion == "aperturar":
            today = _today()
            caja = Caja.objects.filter(
                fecha_apertura__date=today,
                usuario=request.user,
                activa=True,
            ).first()

            if caja:
                return JsonResponse({"error": "Ya hay una caja abierta para hoy."})

            monto = request.POST.get("monto")
            if not monto:
                return JsonResponse({"error": "El monto no puede estar vacío."})

            try:
                monto_decimal = Decimal(monto)
            except (InvalidOperation, ValueError):
                return JsonResponse({"error": "El monto debe ser un número decimal válido."})

            Caja.objects.create(
                usuario=request.user, monto_apertura=monto_decimal, fecha_apertura=today
            )
            return JsonResponse({"success": "Caja abierta con éxito.", "monto": monto})

        return JsonResponse({"error": "Debes seleccionar una opción correcta."})

    return render(request, "caja/apertura_caja.html")


@login_required
def corte_caja(request):
    if request.method == "POST":
        accion = request.POST.get("action")
        if accion == "corte":
            today = _today()
            caja = Caja.objects.filter(
                fecha_apertura__date=today,
                usuario=request.user,
                activa=True,
            ).first()

            if not caja:
                return JsonResponse({
                    "error": "No hay caja para el día.",
                    "redireccion": "ventas/caja/apertura/",
                })

            efectivo_inicial = caja.monto_apertura
            total_movimientos = Movimientos.objects.filter(
                fecha_pago__date=today, usuario=request.user, caja_corte=False
            ).aggregate(
                entradas_totales=Sum('total_pago'),
                efectivo_total=Sum('total_efectivo'),
                cambio_total=Sum('cambio')
            )

            entradas_totales = total_movimientos['entradas_totales'] or Decimal("0.00")
            efectivo_total = total_movimientos['efectivo_total'] or Decimal("0.00")
            cambio_total = total_movimientos['cambio_total'] or Decimal("0.00")

            Movimientos.objects.filter(
                fecha_pago__date=today, usuario=request.user, caja_corte=False
            ).update(caja_corte=True)

            efectivo_final = efectivo_inicial + efectivo_total - cambio_total
            efectivo_final_caja = Decimal(request.POST.get("monto", "0.00"))
            diferencia = efectivo_final_caja - efectivo_final

            caja.monto_cierre = efectivo_final_caja
            caja.fecha_cierre = timezone.now()
            caja.diferencia = diferencia
            caja.activa = False
            caja.save()

            return JsonResponse({
                "success": "Corte satisfactorio" + (" | Sin Movimientos" if not entradas_totales else ""),
                "diferencia": f"{diferencia}",
            })

        return JsonResponse({"error": "Debes seleccionar una opción correcta."})

    return render(request, "caja/corte_caja.html")
