from django.urls import path
from . import views

urlpatterns = [
    # path("export/", views.export_pdf_view, name="ExportPDF"),
    # path("export/<id>/<iva>", views.export_pdf_view, name="ExportPDF"),
    path("login/", views.user_login, name="login"),
    path("logout/", views.user_logout, name="logout"),
    # path("register/", views.register, name="register"),
    path("ventas/", views.ventas_view, name="ventas"),
    path("ventas/nueva/", views.NuevaVentaView.as_view(), name="NuevaVenta"),
    path("ventas/<str:numero_orden>/", views.DetallesVenta, name="DetallesVenta"),
    path("productos/", views.productos_view, name="productos"),
    path("productos/add/", views.productos_add_view, name="AddProducto"),
    path("productos/edit/", views.productos_edit_view, name="EditProducto"),
    path("productos/delete/", views.producto_delete_view, name="DeleteProducto"),
    path("dashboard/", views.dashboard, name="dashboard"),
]
