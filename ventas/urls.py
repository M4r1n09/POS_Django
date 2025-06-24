from django.urls import path
from . import views

urlpatterns = [
    # path("export/", views.export_pdf_view, name="ExportPDF"),
    # path("export/<id>/<iva>", views.export_pdf_view, name="ExportPDF"),
    path("", views.index, name="index"),
    path("login/", views.user_login, name="login"),
    path("logout/", views.user_logout, name="logout"),
    path("register/", views.register, name="register"),
    path("ventas/caja/apertura/", views.apertura_caja, name="caja_apertura"),
    path("ventas/caja/corte", views.corte_caja, name="caja_corte"),
    path("open-cash-register/", views.open_cash_register, name="openCashRegister"),
    path("prueba-cash/", views.prueba_cash, name="pruebaCash"),
    path("ventas/nueva/", views.NuevaVentaView.as_view(), name="NuevaVenta"),
    path("ventas/<str:numero_orden>/", views.DetallesVenta, name="DetallesVenta"),
    path('actualizar-stock/', views.ActualizarStockView, name='ActualizarStockView'),
    # path('buscar-producto-rapido/', views.BuscarProductoRapidoView, name='BuscarProductoRapidoView'),
    path(
        "productos/search/",
        views.SearchProduct,
        name="SearchProductView",
    ),
    path(
        "productos/granel/",
        views.AgregarProductoGranel,  # POST para agregar
        name="AgregarProductoGranel",
    ),
    path(
        "productos/granel/<int:id>/",
        views.EditarProductoGranel,  # PUT/PATCH para editar
        name="EditarProductoGranel",
    ),
    path(
        "productos/pieza/",
        views.AgregarProductoPiezaView,  # POST para agregar
        name="AgregarProductoPieza",
    ),
    # path(
    #     "productos/pieza/<int:id>/",
    #     views.EditarProductosPiezaView,  # PUT/PATCH para editar
    #     name="EditarProductoPieza",
    # ),
    path(
        "borrar_producto/",
        views.BorrarProductoview,  # DELETE para borrar
        name="BorrarProductoview",
    ),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("dashboard/ventas/", views.ventas_view, name="ventas"),
    path("dashboard/Usuarios/", views.usuarios, name="Usuarios"),
    path("dashboard/usuarios/eliminar/", views.eliminar_usuario, name="delete_user"),
    path("dashboard/informes/", views.informes, name="Informes"),
    path("dashboard/proveedores/", views.proveedores, name="Proveedores"),
    path("dashboard/funciones/", views.funciones, name="funciones_proveedores"),
    path("dashboard/productos/", views.productos_view, name="productos"),
]
