from django.shortcuts import render
from .models import cliente, productos


# Create your views here.
def ventas_view(request):
    num_ventas = 60
    context = {"num_ventas": num_ventas}
    return render(request, "ventas.html", context=context)


def clientes_view(request):
    clientes = cliente.objects.all()
    context = {"clientes": clientes}
    return render(request, "clientes.html", context=context)
