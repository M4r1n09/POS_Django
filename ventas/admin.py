from django.contrib import admin
from ventas.models import cliente, productos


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
    list_display = ("sku", "nombre", "precio", "stock")
    search_fields = ("nombre", "precio")
    readonly_fields = ("created_at", "updated_at")
    list_per_page = 50
    ordering = ("sku",)
    list_filter = ()
    filter_horizontal = ()
    fieldsets = ()


admin.site.register(productos, productosAdmin)
admin.site.register(cliente, clienteAdmin)
