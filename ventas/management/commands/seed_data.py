"""
Siembra inicial de datos para SEPAN_POS_MARKET.

Idempotente: se puede ejecutar en cada arranque sin duplicar registros.
Respeta el orden de dependencias de las llaves foraneas:

    1. CustomUser   (sin dependencias; necesario para entrar y abrir caja)
    2. company      (sin dependencias)
    3. Categoria    (sin dependencias)
    4. Subcategoria (sin dependencias)
    5. Marca        (sin dependencias)
    6. ProductoPorPieza / ProductoAGranel (dependen de 3, 4 y 5)

No crea Venta, ProductoVenta, Caja ni Movimientos: son transaccionales
y los genera la operacion normal del punto de venta.
"""

import os

from django.core.management.base import BaseCommand
from django.db import transaction

from ventas.models import (
    Categoria,
    CustomUser,
    Marca,
    ProductoAGranel,
    ProductoPorPieza,
    Subcategoria,
    company,
)


CATEGORIAS = ["Abarrotes", "Bebidas", "Lacteos", "Limpieza", "Botanas"]

SUBCATEGORIAS = [
    "Enlatados",
    "Refrescos",
    "Leche",
    "Jabon",
    "Frituras",
]

MARCAS = ["Generica", "La Costena", "Coca-Cola", "Lala", "Zote"]

PRODUCTOS_PIEZA = [
    # nombre, codigo_barras, categoria, subcategoria, marca, descripcion, stock, precio
    ("Refresco 600ml", "7501055300001", "Bebidas", "Refrescos", "Coca-Cola",
     "Refresco de cola 600 ml", 48, "18.50"),
    ("Leche Entera 1L", "7501020500002", "Lacteos", "Leche", "Lala",
     "Leche entera ultrapasteurizada 1 litro", 36, "26.00"),
    ("Jabon de barra 200g", "7501026000003", "Limpieza", "Jabon", "Zote",
     "Jabon de lavar ropa 200 g", 60, "15.00"),
    ("Atun en agua 140g", "7501017000004", "Abarrotes", "Enlatados", "La Costena",
     "Atun en agua drenado 140 g", 24, "22.50"),
    ("Papas fritas 45g", "7501030000005", "Botanas", "Frituras", "Generica",
     "Botana de papa salada 45 g", 40, "14.00"),
]

PRODUCTOS_GRANEL = [
    # nombre, codigo_barras, categoria, subcategoria, marca, descripcion, stock_gramos, precio_kg
    ("Frijol negro a granel", None, "Abarrotes", "Enlatados", "Generica",
     "Frijol negro a granel, stock en gramos", "25000.00", "32.00"),
    ("Arroz a granel", None, "Abarrotes", "Enlatados", "Generica",
     "Arroz blanco a granel, stock en gramos", "30000.00", "28.00"),
]


class Command(BaseCommand):
    help = "Crea los datos minimos para operar el punto de venta (idempotente)."

    def add_arguments(self, parser):
        parser.add_argument(
            "--skip-superuser",
            action="store_true",
            help="No crear el superusuario aunque existan las variables de entorno.",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        self._crear_superusuario(options["skip_superuser"])
        self._crear_company()
        categorias = self._crear_simples(Categoria, CATEGORIAS, "Categoria")
        subcategorias = self._crear_simples(Subcategoria, SUBCATEGORIAS, "Subcategoria")
        marcas = self._crear_simples(Marca, MARCAS, "Marca")
        self._crear_productos(categorias, subcategorias, marcas)

        self.stdout.write(self.style.SUCCESS("Siembra inicial completada."))

    # ------------------------------------------------------------------
    def _crear_superusuario(self, skip):
        if skip:
            self.stdout.write("  superusuario: omitido por --skip-superuser")
            return

        username = os.getenv("DJANGO_SUPERUSER_USERNAME", "").strip()
        password = os.getenv("DJANGO_SUPERUSER_PASSWORD", "").strip()
        email = os.getenv("DJANGO_SUPERUSER_EMAIL", "").strip()

        if not username or not password:
            self.stdout.write(
                "  superusuario: omitido (faltan DJANGO_SUPERUSER_USERNAME/PASSWORD)"
            )
            return

        user = CustomUser.objects.filter(username=username).first()
        if user:
            self.stdout.write(f"  superusuario: '{username}' ya existe")
            return

        # role es obligatorio en el modelo (sin default ni blank=True)
        CustomUser.objects.create_superuser(
            username=username,
            email=email,
            password=password,
            role="Manager",
        )
        self.stdout.write(self.style.SUCCESS(f"  superusuario: '{username}' creado"))

    # ------------------------------------------------------------------
    def _crear_company(self):
        if company.objects.exists():
            self.stdout.write("  company: ya existe")
            return

        company.objects.create(
            nombre=os.getenv("COMPANY_NOMBRE", "SEPAN POS Market"),
            direccion=os.getenv("COMPANY_DIRECCION", "Domicilio conocido"),
            telefono=os.getenv("COMPANY_TELEFONO", "0000000000"),
            email=os.getenv("COMPANY_EMAIL", "contacto@example.com"),
        )
        self.stdout.write(self.style.SUCCESS("  company: creada"))

    # ------------------------------------------------------------------
    def _crear_simples(self, modelo, nombres, etiqueta):
        creados = 0
        for nombre in nombres:
            _, nuevo = modelo.objects.get_or_create(nombre=nombre)
            creados += int(nuevo)
        self.stdout.write(f"  {etiqueta}: {creados} nuevos de {len(nombres)}")
        return {obj.nombre: obj for obj in modelo.objects.all()}

    # ------------------------------------------------------------------
    def _crear_productos(self, categorias, subcategorias, marcas):
        nuevos = 0

        for nombre, codigo, cat, sub, marca, desc, stock, precio in PRODUCTOS_PIEZA:
            _, creado = ProductoPorPieza.objects.get_or_create(
                codigo_barras=codigo,
                defaults={
                    "nombre": nombre,
                    "categoria": categorias[cat],
                    "subcategoria": subcategorias[sub],
                    "marca": marcas[marca],
                    "descripcion": desc,
                    "stock": stock,
                    "precio": precio,
                },
            )
            nuevos += int(creado)

        for nombre, codigo, cat, sub, marca, desc, stock, precio in PRODUCTOS_GRANEL:
            _, creado = ProductoAGranel.objects.get_or_create(
                nombre=nombre,
                defaults={
                    "codigo_barras": codigo,
                    "categoria": categorias[cat],
                    "subcategoria": subcategorias[sub],
                    "marca": marcas[marca],
                    "descripcion": desc,
                    "stock": stock,
                    "precio_por_kilogramo": precio,
                },
            )
            nuevos += int(creado)

        total = len(PRODUCTOS_PIEZA) + len(PRODUCTOS_GRANEL)
        self.stdout.write(f"  productos: {nuevos} nuevos de {total}")
