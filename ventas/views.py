from django.shortcuts import render, redirect
from .models import cliente, productos
from .forms import AddClienteForm, EditClienteForm, AddProductoForm
from django.contrib import messages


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
    # form_customer_edit = EditClienteForm()
    context = {
        "productos": products,
        "form_products": form_products,
        # "form_customer_edit": form_customer_edit,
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
