from django.shortcuts import render, get_object_or_404, redirect
from django.views.decorators.csrf import csrf_exempt
from django.contrib.contenttypes.models import ContentType
from .models import (
    ProductoPorPieza,
    ProductoAGranel,
    Venta,
    ProductoVenta,
    medio_pago,
    CustomUser,
    Categoria,
    Subcategoria,
    Caja,
    Movimientos,
    Marca,
)
from django.db.models import Q
from django.db.models import Prefetch, Sum
from .forms import (
    ProductoPorPiezaForm,
    ProductoAGranelForm,
    UserRegisterForm,
    MarcaForm,
    CategoriaForm,
    SubcategoriaForm,
)
from django.contrib import messages
from django.views.generic import ListView
from django.http import JsonResponse, HttpResponse
from weasyprint.text.fonts import FontConfiguration
from django.template.loader import get_template
from weasyprint import HTML, CSS
from django.conf import settings
import os
import json
from decimal import Decimal, InvalidOperation
from django.contrib.auth import login, authenticate
from django.contrib.auth import logout
from ventas.utils import (
    ReporteVentas,
    obtener_plot_pie,
    obtener_plot_barras_solidas,
    obtener_plot_barras_color,
)
from datetime import datetime, timedelta
from itertools import chain
from django.utils import timezone
from .decorators import user_is_not_employee, login_required
import pytz
import serial

################################# Funciones para VENTAS ####################################
def open_cash_register(request):
    if request.method == "POST":
        try:
            data = {}
            # Cambia '/dev/ttyUSB0' por el puerto correcto de tu caja registradora
            port = "/dev/ttyUSB0"  # Para Linux

            # Configura el puerto serie
            ser = serial.Serial(port, baudrate=9600, timeout=1)
            ser.write(b"OPEN")  # Envía el comando para abrir la caja
            ser.close()  # Cierra el puerto

            data["opened"] = True
            return JsonResponse(data, safe=False)
        except Exception as e:
            return JsonResponse({"opened": False, "error": str(e)})

    return JsonResponse({"opened": False, "error": "Método no permitido."})


@user_is_not_employee
def ventas_view(request):
    zona_horaria_mexico = pytz.timezone("America/Mexico_City")
    ahora = datetime.now(zona_horaria_mexico)
    filtro = request.GET.get("filtro", "dia")
    if filtro == "semana":
        inicio_semana = ahora - timedelta(
            days=ahora.weekday()
        )
        fin_semana = inicio_semana + timedelta(days=6)
        ventas = Venta.objects.filter(
            fecha_pedido__range=(inicio_semana, fin_semana)
        ).order_by("-fecha_pedido")
    else:
        ventas = Venta.objects.filter(fecha_pedido__date=ahora.date()).order_by(
            "-fecha_pedido"
        )
    num_ventas = ventas.count()
    context = {
        "num_ventas": num_ventas,
        "ventas": ventas,
    }
    return render(request, "ventas/ventas.html", context=context)


@user_is_not_employee
def DetallesVenta(request, numero_orden):
    venta = get_object_or_404(Venta, id=numero_orden)
    productos_venta = ProductoVenta.objects.filter(venta=venta)
    return render(
        request,
        "ventas/detalles_venta.html",
        {"venta": venta, "productos_venta": productos_venta},
    )


class DecimalEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, Decimal):
            return float(obj)
        elif isinstance(obj, datetime):
            return obj.isoformat()
        return super(DecimalEncoder, self).default(obj)


class NuevaVentaView(ListView):
    template_name = "ventas/ventas_nueva.html"
    model = Venta

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect("login")
        today = timezone.now().date()
        caja = Caja.objects.filter(
            fecha_apertura__date=today,
            usuario=request.user,
            fecha_cierre=None,
        ).first()
        if not caja:
            return redirect("caja_apertura")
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
        except Exception as e:
            response_data["error"] = "Ocurrió un error inesperado."
        return JsonResponse(response_data, safe=False)

    def extract_post_data(self, query_dict):
        """Extrae y convierte los datos del POST a un diccionario."""
        return {key: value[0] for key, value in query_dict.lists()}

    def handle_sale(self, data, usuario):
        """Maneja la lógica de la venta."""

        def safe_decimal(value):
            """Convierte un valor a Decimal de manera segura."""
            try:
                return Decimal(value)
            except (ValueError, InvalidOperation):
                return Decimal(0)

        total_efectivo = safe_decimal(data.get("efectivo", 0))
        total_tarjeta = safe_decimal(data.get("tarjeta", 0))
        total_transferencia = safe_decimal(data.get("transferencia", 0))
        total_vales = safe_decimal(data.get("vales", 0))
        total_otro = safe_decimal(data.get("otro", 0))

        pago_total = (
            total_efectivo
            + total_tarjeta
            + total_transferencia
            + total_vales
            + total_otro
        )

        datos = data.get("verts", {})
        venta_total = safe_decimal(datos.get("total", 0))
        cambio = pago_total - venta_total

        if cambio < 0:
            return {"error": "El pago es menor al total de la venta"}
        for producto in datos.get("products", []):
            product_id = producto["id"]
            cantidad = producto["cantidad"]
            # Determinar el modelo de producto según el tipo
            if producto["tipo"] == "Pieza":
                producto_filtrado = get_object_or_404(ProductoPorPieza, pk=product_id)
            elif producto["tipo"] == "Granel":
                producto_filtrado = get_object_or_404(ProductoAGranel, pk=product_id)
            else:
                continue  # Si el tipo no es reconocido, continuar con el siguiente producto
            if float(producto_filtrado.stock) < float(cantidad):
                return {
                    "error": f"No hay suficiente stock de {producto_filtrado.nombre} para la venta."
                }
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
        proceso = self.process_products(datos.get("products", []), venta_instance)
        if proceso:
            try:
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
            except BaseException as ex:
                return {"error": f"{ex}"}

    def verificar_stock(self, productos):

        return True

    def process_products(self, products_data, venta_instance):
        """Procesa los productos de la venta."""
        for producto_data in products_data:
            product_id = producto_data["id"]
            if producto_data["tipo"] == "Pieza":
                producto_actual = get_object_or_404(ProductoPorPieza, pk=product_id)
                cantidad = Decimal(producto_data["cantidad"])
                if producto_actual.stock >= cantidad:
                    producto_actual.stock -= cantidad
                    producto_actual.save()
                    # Crear una instancia de ProductoVenta
                    ProductoVenta.objects.create(
                        venta=venta_instance,
                        content_type=ContentType.objects.get_for_model(
                            ProductoPorPieza
                        ),
                        object_id=producto_actual.id,
                        producto=producto_actual,
                        cantidad=cantidad,
                    )

            elif producto_data["tipo"] == "Granel":
                producto_actual = get_object_or_404(ProductoAGranel, pk=product_id)
                cantidad = Decimal(producto_data["cantidad"])
                if producto_actual.stock >= cantidad:
                    producto_actual.stock -= cantidad
                    producto_actual.save()

                    # Crear una instancia de ProductoVenta
                    ProductoVenta.objects.create(
                        venta=venta_instance,
                        content_type=ContentType.objects.get_for_model(ProductoAGranel),
                        object_id=producto_actual.id,
                        producto=producto_actual,
                        cantidad=cantidad,
                    )
        return True

    def get_context_data(self, **kwargs):
        """Agrega contexto adicional para la plantilla."""
        context = super().get_context_data(**kwargs)

        # Obtener los productos con stock disponible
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

        # Convertir los QuerySets a listas de diccionarios
        context["total_productos"] = list(
            chain(productos_por_pieza, productos_a_granel)
        )

        # Convertir a JSON
        context["productos_granel"] = [
            producto.to_dict() for producto in productos_a_granel
        ]
        context["productos_pieza"] = [
            producto.to_dict() for producto in productos_por_pieza
        ]

        context["moneda"] = "$"

        # print(
        #     f"Granel: {context['productos_granel']}\nProductos: {context['productos_pieza']}"
        # )
        return context


#################################  Sección para productos #################################


@user_is_not_employee
def productos_view(request):
    # Obtener todos los productos por pieza y a granel
    productos_por_pieza = ProductoPorPieza.objects.all()
    productos_a_granel = ProductoAGranel.objects.all()

    # Obtener todas las categorías y subcategorías
    categorias = Categoria.objects.all()
    subcategorias = Subcategoria.objects.all()

    # Formularios para agregar productos
    form_producto_por_pieza = ProductoPorPiezaForm()
    form_producto_a_granel = ProductoAGranelForm()

    context = {
        "productos_por_pieza": productos_por_pieza,
        "productos_a_granel": productos_a_granel,
        "form_producto_por_pieza": form_producto_por_pieza,
        "form_producto_a_granel": form_producto_a_granel,
        "categorias": categorias,
        "subcategorias": subcategorias,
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
    
    # Si no es un POST o el formulario no es válido, redirigir a productos
    return redirect("productos")

# Vista para actualizar stock (agregar a tu views.py)
import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.contrib.auth.decorators import login_required

@login_required
@require_http_methods(["POST"])
def BuscarProductoRapidoView(request):
    try:
        data = json.loads(request.body)
        tipo_busqueda = data.get('tipo_busqueda')
        metodo_busqueda = data.get('metodo_busqueda')
        termino_busqueda = data.get('termino_busqueda', '').strip()
        
        if not tipo_busqueda or not termino_busqueda:
            return JsonResponse({'success': False, 'message': 'Datos incompletos'})
        
        productos_encontrados = []
        
        # Importar tus modelos (ajusta según tu estructura)
        from .models import ProductoPorPieza, ProductoAGranel
        
        # Construir query de búsqueda
        def construir_query(termino, metodo):
            if metodo == 'codigo':
                return Q(codigo_barras__icontains=termino)
            elif metodo == 'nombre':
                return Q(nombre__icontains=termino)
            else:  # ambos
                return Q(codigo_barras__icontains=termino) | Q(nombre__icontains=termino)
        
        query = construir_query(termino_busqueda, metodo_busqueda)
        
        # Buscar en productos por pieza
        if tipo_busqueda in ['pieza', 'ambos']:
            productos_pieza = ProductoPorPieza.objects.filter(query).select_related('categoria')[:10]
            for producto in productos_pieza:
                productos_encontrados.append({
                    'id': producto.id,
                    'nombre': producto.nombre,
                    'codigo_barras': producto.codigo_barras,
                    'categoria': producto.categoria.nombre,
                    'stock': float(producto.stock),
                    'precio': float(producto.precio),
                    'tipo': 'pieza'
                })
        
        # Buscar en productos a granel
        if tipo_busqueda in ['granel', 'ambos']:
            productos_granel = ProductoAGranel.objects.filter(query).select_related('categoria')[:10]
            for producto in productos_granel:
                productos_encontrados.append({
                    'id': producto.id,
                    'nombre': producto.nombre,
                    'codigo_barras': producto.codigo_barras,
                    'categoria': producto.categoria.nombre,
                    'stock': float(producto.stock),
                    'precio_por_kilogramo': float(producto.precio_por_kilogramo),
                    'tipo': 'granel'
                })
        
        # Limitar resultados para evitar sobrecarga
        productos_encontrados = productos_encontrados[:10]
        
        return JsonResponse({
            'success': True,
            'productos': productos_encontrados,
            'total': len(productos_encontrados)
        })
        
    except Exception as e:
        return JsonResponse({'success': False, 'message': f'Error en la búsqueda: {str(e)}'})

# Vista para actualizar stock (mantener la existente)
@login_required
@require_http_methods(["POST"])
def ActualizarStockView(request):
    try:
        data = json.loads(request.body)
        producto_id = data.get('producto_id')
        tipo_producto = data.get('tipo_producto')
        operacion = data.get('operacion')
        cantidad = float(data.get('cantidad', 0))
        stock_final = float(data.get('stock_final', 0))
        
        # Validaciones
        if not producto_id or not tipo_producto or not operacion:
            return JsonResponse({'success': False, 'error': 'Datos incompletos'})
        
        if stock_final < 0:
            return JsonResponse({'success': False, 'error': 'El stock no puede ser negativo'})
        
        # Actualizar según el tipo de producto
        if tipo_producto == 'pieza':
            from .models import ProductoPorPieza
            producto = ProductoPorPieza.objects.get(id=producto_id)
            stock_anterior = producto.stock
            producto.stock = stock_final
            producto.save()
        elif tipo_producto == 'granel':
            from .models import ProductoAGranel
            producto = ProductoAGranel.objects.get(id=producto_id)
            stock_anterior = producto.stock
            producto.stock = stock_final
            producto.save()
        else:
            return JsonResponse({'success': False, 'error': 'Tipo de producto inválido'})
        
        # Opcional: Registrar el movimiento en un log
        # LogMovimientoStock.objects.create(
        #     producto_id=producto_id,
        #     tipo_producto=tipo_producto,
        #     operacion=operacion,
        #     cantidad=cantidad,
        #     stock_anterior=stock_anterior,
        #     stock_nuevo=stock_final,
        #     usuario=request.user,
        #     fecha=timezone.now()
        # )
        
        return JsonResponse({
            'success': True, 
            'message': 'Stock actualizado correctamente',
            'nuevo_stock': stock_final,
            'producto_nombre': producto.nombre
        })
        
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})

# @user_is_not_employee
# def EditarProductosPiezaView(request):
#     if request.method == "POST":
#         product_id = request.POST.get("id_producto_editar")
#         tipo_producto = request.POST.get("tipo_producto")  # Obtener el tipo de producto

#         if tipo_producto == "pieza":
#             product = get_object_or_404(ProductoPorPieza, pk=product_id)
#             form_edit_product = EditProductoPorPiezaForm(request.POST, instance=product)
#         elif tipo_producto == "granel":
#             product = get_object_or_404(ProductoAGranel, pk=product_id)
#             form_edit_product = EditProductoAGranelForm(request.POST, instance=product)
#         else:
#             messages.error(request, "Tipo de producto no válido.")
#             return redirect("productos")

#         if form_edit_product.is_valid():
#             try:
#                 form_edit_product.save()
#                 messages.success(request, "Producto editado exitosamente.")
#             except Exception as e:
#                 messages.error(request, f"Error al editar el producto: {str(e)}")
#                 return redirect("productos")
#         else:
#             messages.error(
#                 request, "Error en el formulario. Por favor, verifica los datos."
#             )

#     return redirect("productos")


def buscar_producto(codigo_barras=None, nombre_producto=None):
    """Busca un producto por código de barras o nombre."""
    if codigo_barras:
        try:
            return ProductoPorPieza.objects.get(codigo_barras=codigo_barras), "pieza"
        except ProductoPorPieza.DoesNotExist:
            try:
                return ProductoAGranel.objects.get(codigo_barras=codigo_barras), "granel"
            except ProductoAGranel.DoesNotExist:
                return None, None
    elif nombre_producto:
        producto_granel = ProductoAGranel.objects.filter(nombre__icontains=nombre_producto)
        if producto_granel.exists():
            return producto_granel.first(), "granel" if producto_granel.count() == 1 else "multiple"
        
        producto_pieza = ProductoPorPieza.objects.filter(nombre__icontains=nombre_producto)
        if producto_pieza.exists():
            return producto_pieza.first(), "pieza" if producto_pieza.count() == 1 else "multiple"
    
    return None, None

def SearchProductoCodigoBarras(request, codigo_barras):
    """Busca un producto por su código de barras."""
    response = {"encontrado": False}
    if request.method == "GET":
        producto, tipo = buscar_producto(codigo_barras=codigo_barras)
        if producto:
            response["encontrado"] = True
            response["producto"] = {
                "id": producto.id,
                "codigo_barras": producto.codigo_barras,
                "nombre": producto.nombre,
                "precio": str(producto.precio) if tipo == "pieza" else str(producto.precio_por_kilogramo),
                "stock": producto.stock,
                "tipo": tipo,
            }
        else:
            response["mensaje"] = "Producto no encontrado en el sistema."
    return JsonResponse(response)

def SearchProductoNombre(request, nombre_producto):
    """Busca un producto por su nombre."""
    response = {"encontrado": False}
    if request.method == "GET":
        producto, tipo = buscar_producto(nombre_producto=nombre_producto)
        if producto:
            if tipo == "multiple":
                response["mensaje"] = "Se encontraron varios productos con ese nombre."
            else:
                response["encontrado"] = True
                response["producto"] = {
                    "id": producto.id,
                    "codigo_barras": producto.codigo_barras,
                    "nombre": producto.nombre,
                    "precio": str(producto.precio) if tipo == "pieza" else str(producto.precio_por_kilogramo),
                    "stock": producto.stock,
                    "tipo": tipo,
                }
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

    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect("dashboard")
        else:
            messages.error(request, "Credenciales inválidas. Intenta de nuevo.")

    return render(request, "autorizacion/login.html")

def user_logout(request):
    today = timezone.now().date()
    caja = Caja.objects.filter(fecha_apertura__date=today, usuario=request.user, fecha_cierre=None).first()
    if caja:
        return redirect("caja_corte")
    logout(request)
    return redirect("login")

def register(request):
    if request.method == "POST":
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.role = form.cleaned_data.get("role")
            user.save()

            username = form.cleaned_data.get("username")
            password = form.cleaned_data.get("password1")
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                return redirect("NuevaVenta")
            else:
                messages.error(request, "Error al autenticar el usuario después del registro.")
    else:
        form = UserRegisterForm()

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
        if caja:
            return redirect("NuevaVenta")
        return redirect("caja_apertura")

    empleados_count = CustomUser .objects.filter(role="Empleado").count()
    staff_count = CustomUser .objects.filter(role__in=["Administrador", "Staff", "Manager"]).count()
    
    productos_por_pieza = ProductoPorPieza.objects.all()
    productos_a_granel = ProductoAGranel.objects.all()
    total_productos = productos_por_pieza.count() + productos_a_granel.count()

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

    empleados_list = CustomUser .objects.filter(role="Empleado")
    staff_list = CustomUser .objects.filter(role="Manager")
    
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
def informes(request):
    auth_redirect = is_authenticated_user(request)
    if auth_redirect:
        return auth_redirect

    resumen_ventas = ReporteVentas()
    titulos, valores = zip(*[(i["semana"], i["total_ventas"]) for i in resumen_ventas.ventas_mes_por_semana()])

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
            "Marca": {"modelo": Marca, "nombre_esp": "marca"},
            "Categoria": {"modelo": Categoria, "nombre_esp": "categoria"},
            "Subcategoria": {"modelo": Subcategoria, "nombre_esp": "subcategoria"},
        }

        if tipo_solicitud not in modelos:
            return JsonResponse({"error": f"Tipo de solicitud '{tipo_solicitud}' no válido"})

        modelo_info = modelos[tipo_solicitud]
        modelo = modelo_info["modelo"]
        nombre_esp = modelo_info["nombre_esp"]

        if modelo.objects.filter(nombre=nombre).exists():
            return JsonResponse({"error": f"Ya existe una {nombre_esp} con nombre {nombre}"})

        try:
            nuevo_objeto = modelo.objects.create(nombre=nombre)
            return JsonResponse({"success": f"Se creó la {nombre_esp} con nombre {nombre}"})
        except Exception as e:
            return JsonResponse({"error": f"Error al crear {nombre_esp}: {str(e)}"})

    return JsonResponse({"error": "Método no permitido"}, status=405)

################################# seccion para Acciones de empleados #################################


@login_required
def apertura_caja(request):
    if request.method == "POST":
        accion = request.POST.get("action")
        if accion == "aperturar":
            today = timezone.now().date()
            caja = Caja.objects.filter(
                fecha_apertura__date=today,
                usuario=request.user,
                fecha_cierre=None,
            ).first()

            if caja:
                return JsonResponse(
                    {"error": "Ya hay una caja abierta para hoy."}
                )

            monto = request.POST.get("monto")
            if not monto:
                return JsonResponse(
                    {"error": "El monto no puede estar vacío."}
                )

            try:
                monto_decimal = Decimal(monto)
            except (InvalidOperation, ValueError):
                return JsonResponse(
                    {"error": "El monto debe ser un número decimal válido."}
                )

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
            zona_horaria_mexico = pytz.timezone("America/Mexico_City")
            today = datetime.now(zona_horaria_mexico).date()
            caja = Caja.objects.filter(
                fecha_apertura__date=today,
                usuario=request.user,
                fecha_cierre=None,
            ).first()

            if not caja:
                return JsonResponse(
                    {
                        "error": "No hay caja para el día.",
                        "redireccion": "ventas/caja/apertura/",
                    }
                )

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
            efectivo_final_caja = Decimal(request.POST.get("monto"))
            diferencia = efectivo_final_caja - efectivo_final

            caja.monto_cierre = efectivo_final_caja
            caja.fecha_cierre = timezone.now()
            caja.diferencia = diferencia
            caja.activa = False
            caja.save()

            return JsonResponse(
                {
                    "success": "Corte satisfactorio" + (" | Sin Movimientos" if not total_movimientos['entradas_totales'] else ""),
                    "diferencia": f"{diferencia}",
                }
            )

        return JsonResponse({"error": "Debes seleccionar una opción correcta."})

    return render(request, "caja/corte_caja.html")
