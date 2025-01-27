from django.db import models
from django.forms import model_to_dict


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


class productos(models.Model):
    nombre = models.CharField(max_length=50)
    codigo_barras = models.CharField(max_length=50, unique=True)
    sku = models.CharField(max_length=50)
    status = models.BooleanField(default=0)
    descripcion = models.TextField()
    stock = models.IntegerField()
    precio = models.DecimalField(max_digits=10, decimal_places=2)
    imagen = models.ImageField(upload_to="productos", null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Producto"
        verbose_name_plural = "Productos"
        ordering = ["nombre"]

        def __str__(self):
            return self.nombre


class Egreso(models.Model):
    fecha_pedido = models.DateField(max_length=255)
    cliente = models.ForeignKey(
        cliente, on_delete=models.SET_NULL, null=True, related_name="clientee"
    )
    total = models.DecimalField(max_digits=20, decimal_places=2, default=0)
    pagado = models.DecimalField(max_digits=20, decimal_places=2, default=0)
    comentarios = models.TextField(blank=True, null=True)
    created = models.DateTimeField(auto_now=True)
    ticket = models.BooleanField(default=True)
    desglosar = models.BooleanField(default=True)
    updated = models.DateTimeField(auto_now_add=True, null=True)

    class Meta:
        verbose_name = "egreso"
        verbose_name_plural = "egresos"
        order_with_respect_to = "fecha_pedido"

    def __str__(self):
        return str(self.id)


class ProductosEgreso(models.Model):
    egreso = models.ForeignKey(Egreso, on_delete=models.CASCADE)
    producto = models.ForeignKey(productos, on_delete=models.CASCADE)
    cantidad = models.DecimalField(max_digits=20, decimal_places=2, null=False)
    precio = models.DecimalField(max_digits=20, decimal_places=2, null=False, default=0)
    subtotal = models.DecimalField(
        max_digits=20, decimal_places=2, null=False, default=0
    )
    iva = models.DecimalField(max_digits=20, decimal_places=2, null=False, default=0)
    total = models.DecimalField(max_digits=20, decimal_places=2, null=False, default=0)
    created = models.DateTimeField(auto_now_add=True)
    entregado = models.BooleanField(default=True)
    devolucion = models.BooleanField(default=False)

    class Meta:
        verbose_name = "producto egreso"
        verbose_name_plural = "productos egreso"
        order_with_respect_to = "created"

    def __str__(self):
        return self.producto

    def toJSON(self):
        item = model_to_dict(self, exclude=["created"])
        return item
