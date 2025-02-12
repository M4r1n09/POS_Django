from django.contrib.auth.models import AbstractUser
from django.db import models
from django.forms import model_to_dict


# class CustomUser(AbstractUser):
#     ROLE_CHOICES = [
#         ("admin", "Admin"),
#         ("user", "User "),
#         # Agrega más roles según sea necesario
#     ]
#     role = models.CharField(max_length=10, choices=ROLE_CHOICES, default="user")


# Create your models here.
class company(models.Model):
    nombre = models.CharField(max_length=50)
    direccion = models.CharField(max_length=100)
    telefono = models.CharField(max_length=15)
    email = models.EmailField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Company"
        verbose_name_plural = "Companys"
        ordering = ["nombre"]

    def __str__(self):
        return self.nombre


class cliente(models.Model):
    nombre = models.CharField(max_length=50)
    apellido = models.CharField(max_length=50)
    codigo = models.CharField(max_length=10, unique=True)
    telefono = models.CharField(max_length=20)
    email = models.EmailField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Cliente"
        verbose_name_plural = "Clientes"
        ordering = ["nombre"]

    def __str__(self):
        return self.nombre + " " + self.apellido


class categoria(models.Model):
    nombre = models.CharField(max_length=50)

    def __str__(self):
        return self.nombre


class subcategoria(models.Model):
    nombre = models.CharField(max_length=50)

    def __str__(self):
        return self.nombre


class Productos(models.Model):
    nombre = models.CharField(max_length=50)
    codigo_barras = models.CharField(max_length=50, unique=True)
    categoria = models.ForeignKey(categoria, on_delete=models.CASCADE)
    subcategoria = models.ForeignKey(subcategoria, on_delete=models.CASCADE, null=True)
    descripcion = models.TextField()
    stock = models.IntegerField()
    precio = models.DecimalField(max_digits=20, decimal_places=2, null=False)
    created_at = models.CharField(max_length=50)
    updated_at = models.CharField(max_length=50)

    class Meta:
        verbose_name = "Producto"
        verbose_name_plural = "Productos"
        ordering = ["nombre"]

    def __str__(self):
        return self.nombre


class medio_pago(models.Model):
    pago_efectivo = models.DecimalField(max_digits=20, decimal_places=2, default=0)
    pago_tarjeta = models.DecimalField(max_digits=20, decimal_places=2, default=0)
    pago_transferencia = models.DecimalField(max_digits=20, decimal_places=2, default=0)
    pago_vales = models.DecimalField(max_digits=20, decimal_places=2, default=0)
    pago_otro = models.DecimalField(max_digits=20, decimal_places=2, default=0)

    class Meta:
        verbose_name = "Medio de Pago"
        verbose_name_plural = "Medios de Pago"
        ordering = ["id"]


class Venta(models.Model):
    total = models.DecimalField(max_digits=20, decimal_places=2, default=0)
    cambio = models.DecimalField(max_digits=20, decimal_places=2, default=0)
    fecha_pedido = models.DateTimeField(auto_now=True)
    tipo_pago = models.ForeignKey(
        medio_pago, on_delete=models.CASCADE, null=True, blank=True
    )
    subtotal = models.DecimalField(
        max_digits=20, decimal_places=2, null=False, default=0
    )

    class Meta:
        verbose_name = "venta"
        verbose_name_plural = "ventas"
        order_with_respect_to = "fecha_pedido"

    # def __str__(self):
    #     return str(self.fecha_pedido)


class ProductoVenta(models.Model):
    venta = models.ForeignKey(Venta, on_delete=models.CASCADE)
    producto = models.ForeignKey(Productos, on_delete=models.CASCADE)
    cantidad = models.DecimalField(max_digits=20, decimal_places=2)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "producto egreso"
        verbose_name_plural = "productos egreso"
        order_with_respect_to = "created"

    @property
    def total(self):
        return round(self.cantidad * self.producto.precio, 2)

    def toJSON(self):
        item = model_to_dict(self, exclude=["created"])
        return item
