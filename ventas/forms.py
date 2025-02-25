from django import forms
from ventas.models import (
    ProductoPorPieza,
    ProductoAGranel,
    Categoria,
    Subcategoria,
    Marca,
)

# CustomUser
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import CustomUser


######################################## sección para crear formularios de usuario ########################################
class UserRegisterForm(UserCreationForm):
    # Campo para seleccionar el rol del usuario
    ROLE_CHOICES = (
        CustomUser.ROLE_CHOICES
    )  # Asumiendo que ya tienes definidos los roles en tu modelo

    role = forms.ChoiceField(choices=ROLE_CHOICES, required=True, label="Rol")

    class Meta:
        model = (
            CustomUser  # Asegúrate de que este sea tu modelo de usuario personalizado
        )
        fields = [
            "username",
            "email",
            "password1",
            "password2",
            "role",
        ]  # Campos que se mostrarán en el formulario

    def clean_email(self):
        email = self.cleaned_data.get("email")
        if CustomUser.objects.filter(email=email).exists():
            raise forms.ValidationError("Este correo electrónico ya está en uso.")
        return email

    def clean_username(self):
        username = self.cleaned_data.get("username")
        if CustomUser.objects.filter(username=username).exists():
            raise forms.ValidationError("Este nombre de usuario ya está en uso.")
        return username


######################################## Sección para Productos ########################################
class ProductoBaseForm(forms.Form):
    TIPO_PRODUCTO_CHOICES = [
        ("pieza", "Por Pieza"),
        ("granel", "A Granel"),
    ]

    tipo_producto = forms.ChoiceField(
        choices=TIPO_PRODUCTO_CHOICES, label="Tipo de Producto"
    )
    nombre = forms.CharField(max_length=50, label="Nombre")
    categoria = forms.ModelChoiceField(
        queryset=Categoria.objects.all(), label="Categoría"
    )
    subcategoria = forms.ModelChoiceField(
        queryset=Subcategoria.objects.all(), label="Subcategoría"
    )
    marca = forms.ModelChoiceField(
        queryset=Marca.objects.all(), required=False, label="Marca"
    )
    codigo_barras = forms.CharField(max_length=50, label="Código de barras")
    descripcion = forms.CharField(widget=forms.Textarea, label="Descripción")
    stock = forms.DecimalField(max_digits=20, decimal_places=2, label="Cantidad")


class AddProductoPorPiezaForm(ProductoBaseForm):
    precio = forms.DecimalField(max_digits=20, decimal_places=2, label="Precio")

    class Meta:
        model = ProductoPorPieza
        fields = [
            "nombre",
            "categoria",
            "subcategoria",
            "codigo_barras",
            "descripcion",
            "stock",
            "precio",
        ]


class AddProductoAGranelForm(ProductoBaseForm):
    precio_por_gramo = forms.DecimalField(
        max_digits=20,
        decimal_places=2,
        label="Precio por Gramo",
    )

    class Meta:
        model = ProductoAGranel
        fields = [
            "nombre",
            "categoria",
            "subcategoria",
            "codigo_barras",
            "descripcion",
            "stock",
            "precio_por_gramo",
        ]


class EditProductoPorPiezaForm(ProductoBaseForm):
    precio = forms.DecimalField(max_digits=20, decimal_places=2, label="Precio")

    class Meta:
        model = ProductoPorPieza
        fields = [
            "nombre",
            "categoria",
            "subcategoria",
            "codigo_barras",
            "descripcion",
            "stock",
            "precio",
        ]

    def __init__(self, *args, **kwargs):
        producto = kwargs.pop("producto", None)
        super().__init__(*args, **kwargs)
        if producto:
            self.fields["tipo_producto"].initial = "pieza"
            self.fields["nombre"].initial = producto.nombre
            self.fields["categoria"].initial = producto.categoria
            self.fields["subcategoria"].initial = producto.subcategoria
            self.fields["codigo_barras"].initial = producto.codigo_barras
            self.fields["descripcion"].initial = producto.descripcion
            self.fields["stock"].initial = producto.stock
            self.fields["precio"].initial = producto.precio


class EditProductoAGranelForm(ProductoBaseForm):
    precio_por_gramo = forms.DecimalField(
        max_digits=20, decimal_places=2, label="Precio por Gramo"
    )

    class Meta:
        model = ProductoAGranel
        fields = [
            "nombre",
            "categoria",
            "subcategoria",
            "codigo_barras",
            "descripcion",
            "stock",
            "precio_por_gramo",
        ]

    def __init__(self, *args, **kwargs):
        producto = kwargs.pop("producto", None)
        super().__init__(*args, **kwargs)
        if producto:
            self.fields["tipo_producto"].initial = "granel"
            self.fields["nombre"].initial = producto.nombre
            self.fields["categoria"].initial = producto.categoria
            self.fields["subcategoria"].initial = producto.subcategoria
            self.fields["codigo_barras"].initial = producto.codigo_barras
            self.fields["descripcion"].initial = producto.descripcion
            self.fields["stock"].initial = producto.stock
            self.fields["precio_por_gramo"].initial = producto.precio_por_gramo
