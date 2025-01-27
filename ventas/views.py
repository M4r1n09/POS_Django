from django.shortcuts import render, redirect
from .models import cliente, productos, Egreso, ProductosEgreso
from .forms import AddClienteForm, EditClienteForm, AddProductoForm, EditProductoForm
from django.contrib import messages
from django.views.generic import ListView
from django.http import JsonResponse, HttpResponse
from weasyprint.text.fonts import FontConfiguration
from django.template.loader import get_template
from weasyprint import HTML, CSS
from django.conf import settings
import os


# Create your views here.
def ventas_view(request):
    num_ventas = 60
    context = {"num_ventas": num_ventas}
    return render(request, "ventas.html", context=context)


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
    products = productos.objects.all()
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
        product = productos.objects.get(pk=request.POST.get("id_producto_editar"))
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
        product = productos.objects.get(pk=request.POST.get("id_producto_eliminar"))
        product.delete()
    return redirect("productos")


class add_ventas(ListView):
    template_name = "add_ventas.html"
    model = Egreso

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
                for i in productos.objects.filter(
                    descripcion__icontains=request.POST["term"]
                )[0:10]:
                    item = i.toJSON()
                    item["value"] = i.descripcion
                    data.append(item)
            else:
                data["error"] = "Ha ocurrido un error"
        except Exception as e:
            data["error"] = str(e)

        return JsonResponse(data, safe=False)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["productos_lista"] = productos.objects.all()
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
