from django.urls import path
from . import views

urlpatterns = [
    # path("clientes/", views.clientes_view, name="clientes"),
    # path("clientes/add/", views.clientes_add_view, name="AddCliente"),
    # path("clientes/edit/", views.clientes_edit_view, name="EditCliente"),
    # path("clientes/delete/", views.clientes_delete_view, name="DeleteCliente"),
    # path("export/", views.export_pdf_view, name="ExportPDF"),
    # path("export/<id>/<iva>", views.export_pdf_view, name="ExportPDF"),
    # path("add_venta/", views.add_ventas.as_view(), name="AddVenta"),
    path("ventas/", views.ventas_view, name="ventas"),
    path("productos/", views.productos_view, name="productos"),
    path("productos/add/", views.productos_add_view, name="AddProducto"),
    path("productos/edit/", views.productos_edit_view, name="EditProducto"),
    path("productos/delete/", views.producto_delete_view, name="DeleteProducto"),
    path("new_sale/", views.new_sale_view.as_view(), name="NewSale"),
    path("venta/<str:numero_orden>/", views.detalles_venta, name="detalles_venta"),
    path("open-cash-register/", views.open_cash_register, name="open_cash_register"),
]
