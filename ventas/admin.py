from django.contrib import admin
from ventas.models import (
    cliente,
    Productos,
    company,
    medio_pago,
    Venta,
    ProductoVenta,
)


# Register your models here.
class clienteAdmin(admin.ModelAdmin):
    list_display = ("id", "nombre", "apellido", "email", "telefono")
    search_fields = ("nombre", "apellido", "email")
    readonly_fields = ("created_at", "updated_at")
    list_per_page = 20
    ordering = ("apellido",)
    list_filter = ()
    filter_horizontal = ()
    fieldsets = ()


class productosAdmin(admin.ModelAdmin):
    list_display = ("categoria", "nombre", "precio", "stock")
    search_fields = ("nombre", "precio")
    readonly_fields = ("created_at", "updated_at")
    list_per_page = 50
    ordering = ("categoria",)
    list_filter = ()
    filter_horizontal = ()
    fieldsets = ()


class companyAdmin(admin.ModelAdmin):
    list_display = ("nombre", "direccion", "telefono")
    search_fields = ("nombre", "direccion")
    readonly_fields = ("created_at", "updated_at")
    list_per_page = 50
    ordering = ("nombre",)
    list_filter = ()
    filter_horizontal = ()
    fieldsets = ()


class medio_pagoAdmin(admin.ModelAdmin):
    list_display = ("id", "pago_efectivo", "pago_transferencia", "pago_tarjeta")
    search_fields = ("id", "pago_efectivo", "pago_transferencia", "pago_tarjeta")
    readonly_fields = ("id", "pago_efectivo", "pago_transferencia", "pago_tarjeta")
    list_per_page = 50
    ordering = ("id",)
    list_filter = ()
    filter_horizontal = ()
    fieldsets = ()


class VentaAdmin(admin.ModelAdmin):
    list_display = ("id", "fecha_pedido", "total", "tipo_pago")
    search_fields = ("fecha_pedido", "total")
    readonly_fields = ("fecha_pedido", "id")
    list_per_page = 50
    ordering = ("fecha_pedido",)
    list_filter = ()
    filter_horizontal = ()
    fieldsets = ()


class egresosAdmin(admin.ModelAdmin):
    list_display = ("id", "producto", "cantidad")
    search_fields = ("producto", "venta")
    readonly_fields = ("created",)
    list_per_page = 50
    ordering = ("producto",)
    list_filter = ()
    filter_horizontal = ()
    fieldsets = ()


admin.site.register(company, companyAdmin)
admin.site.register(Productos, productosAdmin)
admin.site.register(cliente, clienteAdmin)
admin.site.register(Venta, VentaAdmin)
admin.site.register(medio_pago, medio_pagoAdmin)
admin.site.register(ProductoVenta, egresosAdmin)
