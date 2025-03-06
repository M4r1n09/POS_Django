from django.shortcuts import redirect
from django.contrib.auth.decorators import login_required


def user_is_not_employee(view_func):
    @login_required  # Asegúrate de que el usuario esté autenticado
    def _wrapped_view(request, *args, **kwargs):
        if request.user.role == "Empleado":
            return redirect("NuevaVenta")  # Cambia 'NuevaVenta' por el nombre de tu URL
        return view_func(request, *args, **kwargs)

    return _wrapped_view
