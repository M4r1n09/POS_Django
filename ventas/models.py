from django.contrib.auth.models import AbstractUser, Group, Permission
from django.db import models
from django.forms import model_to_dict
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType
from django.contrib.contenttypes.fields import GenericRelation


class CustomUser(AbstractUser):
    ROLE_CHOICES = [
        ("Empleado", "Empleado"),
        ("Administrador", "Administrador"),
        # otros roles
    ]
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)

    # Proporcionar un related_name para evitar conflictos
    groups = models.ManyToManyField(
        Group,
        related_name="customuser_set",  # Cambia esto a un nombre único
        blank=True,
        help_text="The groups this user belongs to. A user will get all permissions granted to each of their groups.",
        verbose_name="groups",
    )

    user_permissions = models.ManyToManyField(
        Permission,
        related_name="customuser_set",  # Cambia esto a un nombre único
        blank=True,
        help_text="Specific permissions for this user.",
        verbose_name="user permissions",
    )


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


class Categoria(models.Model):
    nombre = models.CharField(max_length=50)

    def __str__(self):
        return self.nombre


class Subcategoria(models.Model):
    nombre = models.CharField(max_length=50)

    def __str__(self):
        return self.nombre


class Marca(models.Model):
    nombre = models.CharField(max_length=50)

    def __str__(self):
        return self.nombre


class ProductoPorPieza(models.Model):
    nombre = models.CharField(max_length=50)
    codigo_barras = models.CharField(max_length=50, unique=True)
    categoria = models.ForeignKey(Categoria, on_delete=models.CASCADE)
    subcategoria = models.ForeignKey(Subcategoria, on_delete=models.CASCADE, null=True)
    marca = models.ForeignKey(Marca, on_delete=models.CASCADE, null=True)
    descripcion = models.TextField()
    stock = models.IntegerField()  # Stock en piezas
    precio = models.DecimalField(max_digits=20, decimal_places=2, null=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    producto_venta = GenericRelation("ProductoVenta")

    class Meta:
        verbose_name = "Producto por Pieza"
        verbose_name_plural = "Productos por Pieza"
        ordering = ["nombre"]

    def to_dict(self):
        return {
            "id": self.id,
            "nombre": self.nombre,
            "codigo_barras": self.codigo_barras,
            "categoria": self.categoria.nombre,
            "subcategoria": self.subcategoria.nombre if self.subcategoria else None,
            "marca": self.marca.nombre if self.marca else None,
            "descripcion": self.descripcion,
            "stock": self.stock,
            "precio": self.precio,
        }


class ProductoAGranel(models.Model):
    nombre = models.CharField(max_length=50)
    codigo_barras = models.CharField(max_length=50, unique=True, null=True, blank=True)
    categoria = models.ForeignKey(Categoria, on_delete=models.CASCADE)
    subcategoria = models.ForeignKey(Subcategoria, on_delete=models.CASCADE)
    marca = models.ForeignKey(Marca, on_delete=models.CASCADE)
    descripcion = models.TextField()
    stock = models.DecimalField(max_digits=20, decimal_places=2)  # Stock en gramos
    precio_por_kilogramo = models.DecimalField(
        max_digits=20, decimal_places=2, null=False
    )  # Precio por kilogramo
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    producto_venta = GenericRelation("ProductoVenta")

    class Meta:
        verbose_name = "Producto a Granel"
        verbose_name_plural = "Productos a Granel"
        ordering = ["nombre"]

    def to_dict(self):
        return {
            "id": self.id,
            "nombre": self.nombre,
            "codigo_barras": self.codigo_barras,
            "categoria": self.categoria.nombre,
            "subcategoria": self.subcategoria.nombre if self.subcategoria else None,
            "marca": self.marca.nombre if self.marca else None,
            "descripcion": self.descripcion,
            "stock": self.stock,
            "precio_por_kilogramo": self.precio_por_kilogramo,
        }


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
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    object_id = models.PositiveIntegerField()
    producto = GenericForeignKey("content_type", "object_id")
    cantidad = models.DecimalField(max_digits=20, decimal_places=2)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "producto egreso"
        verbose_name_plural = "productos egreso"
        order_with_respect_to = "created"

    @property
    def total(self):
        if isinstance(self.producto, ProductoPorPieza):
            return round(self.cantidad * self.producto.precio, 2)
        elif isinstance(self.producto, ProductoAGranel):
            return round(self.cantidad * self.producto.precio_por_kilogramo, 2)
        return 0

    def toJSON(self):
        item = model_to_dict(self, exclude=["created"])
        item["producto"] = str(
            self.producto
        )  # O cualquier otro campo que desees mostrar
        return item


class Caja(models.Model):
    fecha_apertura = models.DateTimeField(auto_now_add=True)
    monto_apertura = models.DecimalField(
        max_digits=20, decimal_places=2, default=0, null=False
    )
    monto_cierre = models.DecimalField(
        max_digits=20, decimal_places=2, default=0, blank=True, null=True
    )
    fecha_cierre = models.DateTimeField(blank=True, null=True)
    diferencia = models.DecimalField(
        max_digits=20, decimal_places=2, default=0, null=False
    )
    usuario = models.ForeignKey(
        CustomUser, on_delete=models.CASCADE, blank=True, null=True
    )
    activa = models.BooleanField(blank=True, null=True, default=True)


class Movimientos(models.Model):
    total_pago = models.DecimalField(
        max_digits=20, decimal_places=2, default=0, null=False
    )
    total_efectivo = models.DecimalField(
        max_digits=20, decimal_places=2, default=0, null=False
    )
    cambio = models.DecimalField(max_digits=20, decimal_places=2, default=0, null=False)
    fecha_pago = models.DateTimeField(auto_now_add=True)
    usuario = models.ForeignKey(
        CustomUser, on_delete=models.CASCADE, blank=True, null=True
    )
    caja_corte = models.BooleanField(blank=True, null=True, default=False)
