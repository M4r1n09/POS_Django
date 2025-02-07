from django.shortcuts import render, get_object_or_404
from .models import cliente, Productos, Venta, ProductoVenta, medio_pago
from .forms import AddClienteForm, EditClienteForm, AddProductoForm, EditProductoForm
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

# Create your views here.
def ventas_view(request):
    ventas = Venta.objects.all()
    num_ventas = len(ventas)
    context = {"num_ventas": num_ventas, "ventas": ventas}
    return render(request, "ventas.html", context=context)

def detalles_venta(request, numero_orden):
    # Busca la venta usando el número de orden
    venta = get_object_or_404(Venta, id=numero_orden)
    
    # Obtén los productos asociados a esta venta
    productos_venta = ProductoVenta.objects.filter(venta=venta)

    return render(request, 'detalles_venta.html', {'venta': venta, 'productos_venta': productos_venta})

def clientes_view(request):
    clientes = cliente.objects.all()
    form_customer = AddClienteForm()
    form_customer_edit = EditClienteForm()
    context = {
        "clientes": clientes,
        "form_customer": form_customer,
        "form_customer_edit": form_customer_edit,
    }
    return render(request, "clientes.html", context=context)


def clientes_add_view(request):
    if request.POST:
        form_customer = AddClienteForm(request.POST, request.FILES)
        if form_customer.is_valid():
            try:
                form_customer.save()
            except:
                messages.error(request, "Error al agregar cliente")
                return redirect("clientes")
    return redirect("clientes")


def clientes_edit_view(request):
    if request.POST:
        customer = cliente.objects.get(pk=request.POST.get("id_personal_editar"))
        form_edit_customer = EditClienteForm(
            request.POST, request.FILES, instance=customer
        )
        if form_edit_customer.is_valid():
            try:
                form_edit_customer.save()
            except:
                messages.error(request, "Error al agregar cliente")
                return redirect("clientes")
    return redirect("clientes")


def clientes_delete_view(request):
    if request.POST:
        # print(request.POST)
        customer = cliente.objects.get(pk=request.POST.get("id_personal_eliminar"))
        customer.delete()
    return redirect("clientes")


#################################  Sección para productos #################################


def productos_view(request):
    products = Productos.objects.all()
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
                messages.error(request, "Error al agregar cliente")
                return redirect("productos")
    return redirect("productos")


def producto_delete_view(request):
    if request.POST:
        # print(request.POST)
        product = Productos.objects.get(pk=request.POST.get("id_producto_eliminar"))
        product.delete()
    return redirect("productos")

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

    def post(self, request, *ars, **kwargs):
        data = {}
        try:
            # Obtén el QueryDict
            query_dict = request.POST
            # Convierte el QueryDict a un diccionario normal
            data = {key: value[0] for key, value in query_dict.lists()}
            # Si necesitas convertir el campo 'verts' a un diccionario
            if "verts" in data:
                data["verts"] = json.loads(
                    data["verts"]
                )  # Convierte el string JSON a un diccionario

            if data["action"] == "save":
                # Procesar los datos de pago
                total_efectivo = float(data.get("efectivo", 0) or 0)
                total_tarjeta = float(data.get("tarjeta", 0) or 0)
                total_transferencia = float(data.get("transferencia", 0) or 0)
                total_vales = float(data.get("vales", 0) or 0)
                total_otro = float(data.get("otro", 0) or 0)
                # print(
                #     f"efectivo: {total_efectivo}\n tarjeta: {total_tarjeta}\ntransferencia: {total_transferencia}\nvales: {total_vales}\notro: {total_otro}"
                # )
                total_pago = (
                    total_efectivo
                    + total_tarjeta
                    + total_transferencia
                    + total_vales
                    + total_otro
                )
                # print(f"Total pago: {total_pago}")
                # Obtener el total de la venta
                datos = data["verts"]
                venta_total = float(datos["total"])
                # print(f"Venta total: {venta_total}")
                # Calcular el cambio
                cambio = total_pago - venta_total
                # print(f"Cambio: {cambio}")
                # Guardar el medio de pago

                medio_pago_instance = medio_pago.objects.create(
                    pago_efectivo=total_efectivo,
                    pago_tarjeta=total_tarjeta,
                    pago_transferencia=total_transferencia,
                    pago_vales=total_vales,
                    pago_otro=total_otro,
                )
                # print(medio_pago_instance)

                # Guardar la venta
                venta_instance = Venta.objects.create(
                    total=venta_total, cambio=cambio, tipo_pago=medio_pago_instance, subtotal=venta_total
                )

                # Guardar los productos
                for producto_data in datos.get("products", []):
                    # print(producto_data)
                    producto_id = producto_data["id"]

                    # Obtén el producto usando get
                    try:
                        producto_actual = Productos.objects.get(id=producto_id)
                    except Productos.DoesNotExist:
                        print(f"Producto con ID {producto_id} no encontrado.")
                        continue  # Salta a la siguiente iteración si el producto no existe

                    # print(producto_actual)
                    cantidad = int(producto_data["cantidad"])

                    # Verifica si hay suficiente stock
                    if producto_actual.stock >= cantidad:
                        # Actualiza el stock
                        producto_actual.stock -= cantidad
                        producto_actual.save()  # Guarda los cambios en el stock

                        precio = float(producto_data["precio"])
                        subtotal = cantidad * precio
                        total_producto = subtotal

                        # Crea la instancia de ProductosEgreso
                        ProductoVenta.objects.create(
                            venta=venta_instance,
                            producto=producto_actual,  # Pasa el objeto del producto
                            cantidad=cantidad,
                            precio_unitario=precio,
                            total=total_producto,
                        )
                        print("Se creó el producto")
                    else:
                        print(
                            f"No hay suficiente stock para el producto {producto_actual.nombre}. Stock actual: {producto_actual.stock}, cantidad solicitada: {cantidad}."
                        )

                data["success"] = "Venta guardada exitosamente."
                data["cambio"] = cambio

        except Exception as e:
            data["error"] = str(e)

        return JsonResponse(data, safe=False)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["productos_lista"] = Productos.objects.all()
        
        # Obtener todos los productos
        productos_ = Productos.objects.all()
        data = list(productos_.values())
        
        context["productos_json"] = json.dumps(data, cls=DecimalEncoder)  # Usar el encoder personalizado
        context["clientes_lista"] = cliente.objects.all()
        context["moneda"] = "$"
        return context


################################# sección para ventas #########################################
class add_ventas(ListView):
    template_name = "add_ventas.html"
    model = Venta

    def dispatch(self, request, *args, **kwargs):
        return super().dispatch(request, *args, **kwargs)

    """
    def get_queryset(self):
        return ProductosPreventivo.objects.filter(
            preventivo=self.kwargs['id']
        )
    """

    def post(self, request, *ars, **kwargs):
        data = {}
        try:
            action = request.POST["action"]
            if action == "autocomplete":
                data = []
                for i in Productos.objects.filter(
                    descripcion__icontains=request.POST["term"]
                )[0:10]:
                    item = i.toJSON()
                    item["value"] = i.descripcion
                    data.append(item)
            # elif action == "save":
            #     total = float(request.POST["efectivo"])
            #     total = total + float(request.POST["tarjeta"])
            #     total = total + float(request.POST["trasnferencia"])
            #     total = total + float(request.POST["vales"])
            #     total = total + float(request.POST["otro"])
            #     fecha = request.POST["fecha"]
            #     id_cliente = request.POST["id_cliente"]
            #     customer = cliente.objects.get(pk=id_cliente)
            #     datos = json.loads(request.POST["verts"])
            #     total_venta = float(datos["total"])
            #     ticket = request.POST["ticket"]
            #     desglosar_iva_num = int(request.POST["desglosar"])
            #     if desglosar_iva_num == 0:
            #         desglosar_iva_num = False
            #     elif desglosar_iva_num == 1:
            #         desglosar_iva_num = True
            else:
                data["error"] = "Ha ocurrido un error"
        except Exception as e:
            data["error"] = str(e)

        return JsonResponse(data, safe=False)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["productos_lista"] = Productos.objects.all()
        context["clientes_lista"] = cliente.objects.all()
        return context


def export_pdf_view(request, id, iva):
    # print(id)
    template = get_template("ticket.html")
    # print(id)
    subtotal = 0
    iva_suma = 0

    venta = Egreso.objects.get(pk=float(id))
    datos = ProductosEgreso.objects.filter(egreso=venta)
    for i in datos:
        subtotal = subtotal + float(i.subtotal)
        iva_suma = iva_suma + float(i.iva)

    empresa = "Mi empresa S.A. De C.V"
    context = {
        "num_ticket": id,
        "iva": iva,
        "fecha": venta.fecha_pedido,
        "cliente": venta.cliente.nombre,
        "items": datos,
        "total": venta.total,
        "empresa": empresa,
        "comentarios": venta.comentarios,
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
