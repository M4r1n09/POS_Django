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
        ]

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
class ProductoPorPiezaForm(forms.ModelForm):
    class Meta:
        model = ProductoPorPieza
        fields = [
            "nombre",
            "codigo_barras",
            "categoria",
            "subcategoria",
            "marca",
            "descripcion",
            "stock",
            "precio",
        ]

    def __init__(self, *args, **kwargs):
        super(ProductoPorPiezaForm, self).__init__(*args, **kwargs)
        self.fields["categoria"].queryset = Categoria.objects.all()
        self.fields["subcategoria"].queryset = Subcategoria.objects.all()
        self.fields["marca"].queryset = Marca.objects.all()


class ProductoAGranelForm(forms.ModelForm):
    class Meta:
        model = ProductoAGranel
        fields = [
            "nombre",
            "codigo_barras",
            "categoria",
            "subcategoria",
            "marca",
            "descripcion",
            "stock",
            "precio_por_kilogramo",
        ]

    def __init__(self, *args, **kwargs):
        super(ProductoAGranelForm, self).__init__(*args, **kwargs)
        self.fields["categoria"].queryset = Categoria.objects.all()
        self.fields["subcategoria"].queryset = Subcategoria.objects.all()
        self.fields["marca"].queryset = Marca.objects.all()


class MarcaForm(forms.ModelForm):
    class Meta:
        model = Marca
        fields = ["nombre"]


class CategoriaForm(forms.ModelForm):
    class Meta:
        model = Categoria
        fields = ["nombre"]


class SubcategoriaForm(forms.ModelForm):
    class Meta:
        model = Subcategoria
        fields = ["nombre"]
