from django import forms
from ventas.models import Productos

# CustomUser
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User


# class UserRegisterForm(UserCreationForm):
#     role = forms.ChoiceField(choices=CustomUser.ROLE_CHOICES)

#     class Meta:
#         model = CustomUser
#         fields = ["username", "password1", "password2", "role"]


# class AddClienteForm(forms.ModelForm):
#     class Meta:
#         model = cliente
#         fields = ("nombre", "apellido", "codigo", "telefono", "email")
#         labels = {
#             "nombre": "Nombre",
#             "apellido": "Apellido",
#             "codigo": "Codigo",
#             "telefono": "Telefono",
#             "email": "Email",
#         }


# class EditClienteForm(forms.ModelForm):
#     class Meta:
#         model = cliente
#         fields = ("nombre", "apellido", "codigo", "telefono", "email")
#         labels = {
#             "nombre": "Nombre",
#             "apellido": "Apellido",
#             "codigo": "Codigo",
#             "telefono": "Telefono",
#             "email": "Email",
#         }
#         widgets = {
#             "nombre": forms.TextInput(
#                 attrs={
#                     "type": "text",
#                     "id": "nombre_editar",
#                     "class": "form-control",
#                     "placeholder": "Ingrese el nombre del cliente",
#                 }
#             ),
#             "apellido": forms.TextInput(
#                 attrs={
#                     "type": "text",
#                     "id": "apellido_editar",
#                     "class": "form-control",
#                     "placeholder": "Ingrese el apellido del cliente",
#                 }
#             ),
#             "codigo": forms.TextInput(
#                 attrs={
#                     "type": "text",
#                     "id": "codigo_editar",
#                     "class": "form-control",
#                     "placeholder": "Ingrese el codigo del cliente",
#                 }
#             ),
#             "telefono": forms.TextInput(
#                 attrs={
#                     "type": "text",
#                     "id": "telefono_editar",
#                     "class": "form-control",
#                     "placeholder": "Ingrese el telefono del cliente",
#                 }
#             ),
#             "email": forms.EmailInput(
#                 attrs={
#                     "type": "email",
#                     "id": "email_editar",
#                     "class": "form-control",
#                     "placeholder": "Ingrese el email del cliente",
#                 }
#             ),
#         }


######################################## Sección para Productos ########################################
class AddProductoForm(forms.ModelForm):
    class Meta:
        model = Productos
        fields = (
            "nombre",
            "categoria",
            "subcategoria",
            "codigo_barras",
            "descripcion",
            "stock",
            "precio",
        )
        labels = {
            "nombre": "Nombre",
            "categoria": "Categoria",
            "subcategoria": "Subcategoria",
            "codigo_barras": "Codigo de barras",
            "descripcion": "Descripcion",
            "stock": "Cantidad",
            "precio": "Precio",
        }


class EditProductoForm(forms.ModelForm):
    class Meta:
        model = Productos
        fields = (
            "nombre",
            "categoria",
            "subcategoria",
            "codigo_barras",
            "descripcion",
            "stock",
            "precio",
        )
        labels = {
            "nombre": "Nombre",
            "categoria": "Categoría",
            "subcategoria": "Subcategoría",
            "codigo_barras": "Código de barras",
            "descripcion": "Descripción",
            "stock": "Cantidad",
            "precio": "Precio",
        }
        widgets = {
            "nombre": forms.TextInput(
                attrs={
                    "id": "nombre_editar",
                    "class": "form-control",
                    "placeholder": "Ingrese el nombre del producto",
                    # "readonly": "readonly",  # Campo no editable
                }
            ),
            "categoria": forms.Select(
                attrs={
                    "id": "categoria_editar",
                    "class": "form-control",
                }
            ),
            "subcategoria": forms.Select(
                attrs={
                    "id": "subcategoria_editar",
                    "class": "form-control",
                }
            ),
            "codigo_barras": forms.TextInput(
                attrs={
                    "id": "codigo_barras_editar",
                    "class": "form-control",
                    "placeholder": "Ingrese el código de barras del producto",
                    # "readonly": "readonly",  # Campo no editablek
                }
            ),
            "descripcion": forms.Textarea(
                attrs={
                    "id": "descripcion_editar",
                    "class": "form-control",
                    "placeholder": "Ingrese la descripción del producto",
                    "rows": 3,  # Puedes ajustar el número de filas
                    # "readonly": "readonly",  # Campo no editable
                }
            ),
            "stock": forms.NumberInput(
                attrs={
                    "id": "stock_editar",
                    "class": "form-control",
                    "placeholder": "Ingrese la cantidad del producto",
                    "required": True,
                }
            ),
            "precio": forms.NumberInput(
                attrs={
                    "id": "precio_editar",
                    "class": "form-control",
                    "placeholder": "Ingrese el precio del producto",
                    "step": "0.01",
                    "required": True,
                }
            ),
        }
