from django.urls import path
from . import views

urlpatterns = [
    path("", views.clintes_view, name="clientes"),
]