"""Tests del flujo de venta de SEPAN_POS_MARKET.

Cubren el camino feliz (apertura -> venta mixta -> corte), los rechazos
esperados y las regresiones de los bloqueantes B3, B4 y B5 del handoff.
"""

from decimal import Decimal
from unittest.mock import patch

from django.test import TestCase
from django.urls import reverse

from .models import (
    Caja,
    Categoria,
    CustomUser,
    Marca,
    Movimientos,
    ProductoAGranel,
    ProductoPorPieza,
    ProductoVenta,
    Subcategoria,
    Venta,
    medio_pago,
)
from .views import NuevaVentaView


class FlujoVentaTests(TestCase):
    """Flujo completo contra la base de datos de pruebas."""

    def setUp(self):
        self.usuario = CustomUser.objects.create_user(
            username="cajero_test",
            password="Clave#Segura2026",
            email="cajero@example.com",
            role="Manager",
        )
        self.client.force_login(self.usuario)

        categoria = Categoria.objects.create(nombre="Abarrotes")
        subcategoria = Subcategoria.objects.create(nombre="Secos")
        marca = Marca.objects.create(nombre="Genérica")

        self.pieza = ProductoPorPieza.objects.create(
            nombre="Refresco",
            codigo_barras="750000000001",
            categoria=categoria,
            subcategoria=subcategoria,
            marca=marca,
            descripcion="Pieza de prueba",
            stock=24,
            precio=Decimal("10.00"),
        )
        self.granel = ProductoAGranel.objects.create(
            nombre="Café",
            codigo_barras="750000000002",
            categoria=categoria,
            subcategoria=subcategoria,
            marca=marca,
            descripcion="Granel de prueba",
            stock=Decimal("30000.00"),
            precio_por_kilogramo=Decimal("100.00"),
        )

    # --- utilidades -------------------------------------------------

    def _abrir_caja(self, monto="500"):
        return self.client.post(
            reverse("caja_apertura"), {"action": "aperturar", "monto": monto}
        )

    def _datos_venta(self, total="70", efectivo="117", productos=None):
        if productos is None:
            productos = [
                {"id": self.pieza.id, "tipo": "Pieza", "cantidad": "2"},
                {"id": self.granel.id, "tipo": "Granel", "cantidad": "0.5"},
            ]
        return {
            "efectivo": efectivo,
            "tarjeta": "0",
            "transferencia": "0",
            "vales": "0",
            "otro": "0",
            "verts": {"total": total, "products": productos},
        }

    # --- camino feliz -----------------------------------------------

    def test_venta_sin_caja_redirige_a_apertura(self):
        respuesta = self.client.get(reverse("NuevaVenta"))
        self.assertRedirects(respuesta, reverse("caja_apertura"))

    def test_apertura_de_caja(self):
        respuesta = self._abrir_caja()
        self.assertEqual(respuesta.status_code, 200)
        self.assertIn("success", respuesta.json())
        self.assertEqual(Caja.objects.count(), 1)

    def test_doble_apertura_es_rechazada(self):
        self._abrir_caja()
        respuesta = self._abrir_caja()
        self.assertIn("error", respuesta.json())
        self.assertEqual(Caja.objects.count(), 1)

    def test_venta_mixta_descuenta_stock_y_registra(self):
        self._abrir_caja()
        resultado = NuevaVentaView().handle_sale(
            self._datos_venta(), self.usuario
        )

        self.assertIn("success", resultado)
        self.assertEqual(resultado["cambio"], 47.0)

        self.pieza.refresh_from_db()
        self.granel.refresh_from_db()
        self.assertEqual(self.pieza.stock, 22)
        self.assertEqual(self.granel.stock, Decimal("29999.50"))

        self.assertEqual(Venta.objects.count(), 1)
        self.assertEqual(ProductoVenta.objects.count(), 2)
        self.assertEqual(Movimientos.objects.count(), 1)

        venta = Venta.objects.get()
        self.assertEqual(venta.total, Decimal("70.00"))
        self.assertEqual(venta.cambio, Decimal("47.00"))

    def test_corte_sin_caja_informa_error(self):
        respuesta = self.client.post(reverse("caja_corte"), {"action": "corte"})
        self.assertIn("error", respuesta.json())

    def test_corte_con_diferencia_cero(self):
        self._abrir_caja()
        NuevaVentaView().handle_sale(self._datos_venta(), self.usuario)

        respuesta = self.client.post(
            reverse("caja_corte"),
            {"action": "corte", "monto": "570"},
        )
        self.assertEqual(respuesta.status_code, 200)
        self.assertIn("success", respuesta.json())
        self.assertEqual(respuesta.json()["diferencia"], "0.00")

    # --- rechazos ---------------------------------------------------

    def test_pago_insuficiente_es_rechazado(self):
        self._abrir_caja()
        resultado = NuevaVentaView().handle_sale(
            self._datos_venta(efectivo="10"), self.usuario
        )
        self.assertIn("error", resultado)
        self.assertEqual(Venta.objects.count(), 0)
        self.assertEqual(medio_pago.objects.count(), 0)

    def test_stock_insuficiente_es_rechazado(self):
        self._abrir_caja()
        productos = [{"id": self.pieza.id, "tipo": "Pieza", "cantidad": "999"}]
        resultado = NuevaVentaView().handle_sale(
            self._datos_venta(total="9990", efectivo="9990", productos=productos),
            self.usuario,
        )
        self.assertIn("error", resultado)
        self.pieza.refresh_from_db()
        self.assertEqual(self.pieza.stock, 24)
        self.assertEqual(Venta.objects.count(), 0)

    # --- regresiones de los bloqueantes -----------------------------

    def test_b4_fallo_en_movimientos_revierte_todo(self):
        """B4: sin transaction.atomic quedaban venta y stock inconsistentes."""
        self._abrir_caja()
        antes = (
            Venta.objects.count(),
            medio_pago.objects.count(),
            Movimientos.objects.count(),
            self.pieza.stock,
        )

        with patch(
            "ventas.views.Movimientos.objects.create",
            side_effect=RuntimeError("fallo simulado"),
        ):
            with self.assertRaises(RuntimeError):
                NuevaVentaView().handle_sale(self._datos_venta(), self.usuario)

        self.pieza.refresh_from_db()
        despues = (
            Venta.objects.count(),
            medio_pago.objects.count(),
            Movimientos.objects.count(),
            self.pieza.stock,
        )
        self.assertEqual(antes, despues)

    def test_b5_reguardar_venta_no_mueve_la_fecha(self):
        """B5: con auto_now=True, editar una venta la sacaba de su dia."""
        venta = Venta.objects.create(total=Decimal("10.00"), subtotal=Decimal("10.00"))
        fecha_original = venta.fecha_pedido

        venta.total = Decimal("20.00")
        venta.save()
        venta.refresh_from_db()

        self.assertEqual(venta.fecha_pedido, fecha_original)

    def test_b3_register_exige_autenticacion(self):
        """B3: /register/ permitia crear un Manager sin sesion."""
        self.client.logout()
        respuesta = self.client.get(reverse("register"))
        self.assertEqual(respuesta.status_code, 302)
        self.assertIn(reverse("login"), respuesta["Location"])

    def test_b3_register_no_cambia_la_sesion_del_manager(self):
        respuesta = self.client.post(
            reverse("register"),
            {
                "username": "nuevo_empleado",
                "email": "nuevo@example.com",
                "password1": "Otra#Clave2026",
                "password2": "Otra#Clave2026",
                "role": "Empleado",
            },
        )
        self.assertRedirects(respuesta, reverse("Usuarios"))
        self.assertEqual(
            int(self.client.session["_auth_user_id"]), self.usuario.id
        )
        self.assertTrue(
            CustomUser.objects.filter(
                username="nuevo_empleado", role="Empleado"
            ).exists()
        )

    # --- superusuarios fuera de la pantalla de Usuarios --------------

    def test_superusuario_no_aparece_en_la_lista_de_usuarios(self):
        """Un superusuario con rol Manager no debe listarse como Staff."""
        CustomUser.objects.create_superuser(
            username="root_tecnico",
            password="Clave#Root2026",
            email="root@example.com",
            role="Manager",
        )
        respuesta = self.client.get(reverse("Usuarios"))
        self.assertEqual(respuesta.status_code, 200)
        self.assertNotIn("root_tecnico", respuesta.content.decode())
        self.assertIn("cajero_test", respuesta.content.decode())

    def test_superusuario_no_se_puede_eliminar(self):
        root = CustomUser.objects.create_superuser(
            username="root_tecnico",
            password="Clave#Root2026",
            email="root@example.com",
            role="Manager",
        )
        respuesta = self.client.post(
            reverse("delete_user"), {"user_id": root.id}, follow=True
        )
        self.assertEqual(respuesta.status_code, 200)
        self.assertTrue(CustomUser.objects.filter(pk=root.pk).exists())

    def test_dashboard_no_cuenta_superusuarios(self):
        CustomUser.objects.create_superuser(
            username="root_tecnico",
            password="Clave#Root2026",
            email="root@example.com",
            role="Manager",
        )
        respuesta = self.client.get(reverse("dashboard"))
        self.assertEqual(respuesta.status_code, 200)
        # Solo cajero_test (Manager, no superusuario).
        self.assertEqual(respuesta.context["employes_count"], 1)
