from django.contrib import admin
from ventas.models import (
    ProductoAGranel,
    ProductoPorPieza,
    Categoria,
    Subcategoria,
    Marca,
    company,
    medio_pago,
    Venta,
    ProductoVenta,
    CustomUser,
    Caja,
    Movimientos,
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


class ProductoPorPiezaAdmin(admin.ModelAdmin):
    list_display = ("nombre", "codigo_barras", "categoria", "precio", "stock")
    search_fields = ("nombre", "codigo_barras", "precio")
    readonly_fields = ("created_at", "updated_at")
    list_per_page = 50
    ordering = ("categoria",)
    list_filter = ("categoria",)
    filter_horizontal = ()
    fieldsets = ()


class ProductoAGranelAdmin(admin.ModelAdmin):
    list_display = (
        "nombre",
        "codigo_barras",
        "categoria",
        "precio_por_kilogramo",
        "stock",
    )
    search_fields = ("nombre", "codigo_barras", "precio_por_kilogramo")
    readonly_fields = ("created_at", "updated_at")
    list_per_page = 50
    ordering = ("categoria",)
    list_filter = ("categoria",)
    filter_horizontal = ()
    fieldsets = ()


class ProductoVentaAdmin(admin.ModelAdmin):
    list_display = ("venta", "producto", "cantidad", "total", "created")
    search_fields = (
        "producto__nombre",
        "venta__id",
    )  # Asegúrate de que 'venta' tenga un campo 'id' o similar
    readonly_fields = ("created",)
    list_per_page = 50
    ordering = ("created",)
    list_filter = ()
    filter_horizontal = ()
    fieldsets = ()


class CategoriaAdmin(admin.ModelAdmin):
    list_display = ("id", "nombre")
    search_fields = ("nombre",)
    list_per_page = 50
    ordering = ("nombre",)


class SubcategoriaAdmin(admin.ModelAdmin):
    list_display = ("id", "nombre")
    search_fields = ("nombre",)
    list_per_page = 50
    ordering = ("nombre",)


class MarcaAdmin(admin.ModelAdmin):
    list_display = ("id", "nombre")
    search_fields = ("nombre",)
    list_per_page = 50
    ordering = ("nombre",)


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


class CustomUserAdmin(admin.ModelAdmin):
    list_display = ("username", "email", "is_staff", "is_active", "role")
    search_fields = ("username", "email")
    list_per_page = 50
    ordering = ("username",)
    list_filter = ()


class CajaAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "fecha_apertura",
        "fecha_cierre",
        "diferencia",
        "usuario",
        "activa",
    )
    search_fields = ("fecha_apertura", "fecha_cierre")
    readonly_fields = ("fecha_apertura", "fecha_cierre", "diferencia")
    list_per_page = 50
    ordering = ("-fecha_apertura",)
    list_filter = ()


class MovimientosAdmin(admin.ModelAdmin):
    list_display = ("id", "total_pago", "fecha_pago", "usuario", "caja_corte")
    search_fields = ("usuario", "fecha_pago")
    readonly_fields = ("usuario", "fecha_pago")
    list_per_page = 50
    ordering = ("-fecha_pago",)


# Registro de los modelos en el admin
admin.site.register(ProductoPorPieza, ProductoPorPiezaAdmin)
admin.site.register(ProductoAGranel, ProductoAGranelAdmin)
admin.site.register(Categoria, CategoriaAdmin)
admin.site.register(Subcategoria, SubcategoriaAdmin)
admin.site.register(Marca, MarcaAdmin)
admin.site.register(company, companyAdmin)
admin.site.register(Venta, VentaAdmin)
admin.site.register(medio_pago, medio_pagoAdmin)
admin.site.register(ProductoVenta, ProductoVentaAdmin)
admin.site.register(CustomUser, CustomUserAdmin)
admin.site.register(Caja, CajaAdmin)
admin.site.register(Movimientos, MovimientosAdmin)
