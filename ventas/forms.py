from django import forms
from ventas.models import cliente, Productos


class AddClienteForm(forms.ModelForm):
    class Meta:
        model = cliente
        fields = ("nombre", "apellido", "codigo", "telefono", "email")
        labels = {
            "nombre": "Nombre",
            "apellido": "Apellido",
            "codigo": "Codigo",
            "telefono": "Telefono",
            "email": "Email",
        }


class EditClienteForm(forms.ModelForm):
    class Meta:
        model = cliente
        fields = ("nombre", "apellido", "codigo", "telefono", "email")
        labels = {
            "nombre": "Nombre",
            "apellido": "Apellido",
            "codigo": "Codigo",
            "telefono": "Telefono",
            "email": "Email",
        }
        widgets = {
            "nombre": forms.TextInput(
                attrs={
                    "type": "text",
                    "id": "nombre_editar",
                    "class": "form-control",
                    "placeholder": "Ingrese el nombre del cliente",
                }
            ),
            "apellido": forms.TextInput(
                attrs={
                    "type": "text",
                    "id": "apellido_editar",
                    "class": "form-control",
                    "placeholder": "Ingrese el apellido del cliente",
                }
            ),
            "codigo": forms.TextInput(
                attrs={
                    "type": "text",
                    "id": "codigo_editar",
                    "class": "form-control",
                    "placeholder": "Ingrese el codigo del cliente",
                }
            ),
            "telefono": forms.TextInput(
                attrs={
                    "type": "text",
                    "id": "telefono_editar",
                    "class": "form-control",
                    "placeholder": "Ingrese el telefono del cliente",
                }
            ),
            "email": forms.EmailInput(
                attrs={
                    "type": "email",
                    "id": "email_editar",
                    "class": "form-control",
                    "placeholder": "Ingrese el email del cliente",
                }
            ),
        }


######################################## Sección para Productos ########################################
class AddProductoForm(forms.ModelForm):
    class Meta:
        model = Productos
        fields = ("nombre", "categoria", "codigo_barras", "stock", "precio")
        labels = {
            "nombre": "Nombre",
            "categoria": "Categoria",
            "codigo_barras": "Codigo de barras",
            "stock": "Stock",
            "precio": "Precio",
        }


class EditProductoForm(forms.ModelForm):
    class Meta:
        model = Productos
        fields = ("categoria", "codigo_barras", "stock", "precio")
        labels = {
            "categoria": "Categoria",
            "codigo_barras": "Codigo de Barras",
            "stock": "Cantidad",
            "precio": "Precio",
        }
        widgets = {
            "categoria": forms.TextInput(
                attrs={
                    "type": "text",
                    "id": "categoria_editar",
                    "class": "form-control",
                    "placeholder": "Ingrese la categoria del producto",
                }
            ),
            "codigo_barras": forms.TextInput(
                attrs={
                    "type": "text",
                    "id": "codigo_barras_editar",
                    "class": "form-control",
                    "placeholder": "Ingrese el codigo de barras del producto",
                }
            ),
            "stock": forms.NumberInput(
                attrs={
                    "type": "number",
                    "id": "stock_editar",
                    "class": "form-control",
                    "placeholder": "Ingrese la cantidad del producto",
                }
            ),
            "precio": forms.NumberInput(
                attrs={
                    "type": "number",
                    "id": "precio_editar",
                    "class": "form-control",
                    "placeholder": "Ingrese el precio del producto",
                }
            ),
        }
