from django.urls import path
from . import views

urlpatterns = [
    # path("export/", views.export_pdf_view, name="ExportPDF"),
    # path("export/<id>/<iva>", views.export_pdf_view, name="ExportPDF"),
    path("login/", views.user_login, name="login"),
    path("logout/", views.user_logout, name="logout"),
    path("register/", views.register, name="register"),
    path("dashboard/ventas/", views.ventas_view, name="ventas"),
    path("ventas/nueva/", views.NuevaVentaView.as_view(), name="NuevaVenta"),
    path("ventas/<str:numero_orden>/", views.DetallesVenta, name="DetallesVenta"),
    path("dashboard/productos/", views.productos_view, name="productos"),
    path(
        "productos/granel/",
        views.AgregarProductosGranelView,  # POST para agregar
        name="AgregarProductoGranel",
    ),
    path(
        "productos/granel/<int:id>/",
        views.EditarProductosGranelView,  # PUT/PATCH para editar
        name="EditarProductoGranel",
    ),
    path(
        "productos/granel/<int:id>/borrar/",
        views.BorrarProductoGranelView,  # DELETE para borrar
        name="BorrarProductoGranel",
    ),
    path(
        "productos/pieza/",
        views.AgregarProductosPiezaView,  # POST para agregar
        name="AgregarProductoPieza",
    ),
    path(
        "productos/pieza/<int:id>/",
        views.EditarProductosPiezaView,  # PUT/PATCH para editar
        name="EditarProductoPieza",
    ),
    path(
        "productos/pieza/<int:id>/borrar/",
        views.BorrarProductoPiezaview,  # DELETE para borrar
        name="BorrarProductoPieza",
    ),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("dashboard/empleados", views.empleados, name="Empleados"),
    path("dashboard/informes", views.informes, name="Informes"),
    path("dashboard/proveedores", views.proveedores, name="Proveedores"),
]
