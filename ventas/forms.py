from django import forms
from ventas.models import cliente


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
