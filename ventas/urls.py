from django.urls import path
from . import views

urlpatterns = [
    # path("export/", views.export_pdf_view, name="ExportPDF"),
    # path("export/<id>/<iva>", views.export_pdf_view, name="ExportPDF"),
    path("login/", views.user_login, name="login"),
    path("logout/", views.user_logout, name="logout"),
    # path("register/", views.register, name="register"),
    path("ventas/", views.ventas_view, name="ventas"),
    path("productos/", views.productos_view, name="productos"),
    path("productos/add/", views.productos_add_view, name="AddProducto"),
    path("productos/edit/", views.productos_edit_view, name="EditProducto"),
    path("productos/delete/", views.producto_delete_view, name="DeleteProducto"),
    path("new_sale/", views.new_sale_view.as_view(), name="NewSale"),
    path("venta/<str:numero_orden>/", views.detalles_venta, name="detalles_venta"),
    path("dashboard/", views.dashboard, name="dashboard"),
]
