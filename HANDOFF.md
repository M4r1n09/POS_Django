# Handoff — SEPAN_POS_MARKET (POS_Django)

**Fecha:** 2026-12-30
**Rama de trabajo:** `develop`
**Estado:** bloqueantes B1–B5 cerrados y con tests. Base limpia. Manual de usuario escrito.
**Objetivo inmediato:** desplegar en tienda y validar en hardware real.

---

## 1. Entorno

| Elemento | Valor |
|---|---|
| Ruta local | `/home/idi_001/Documents/Proyects/Personal/POS_Django` |
| Remoto | `git@github.com-personal:M4r1n09/POS_Django.git` |
| Cuenta GitHub | `M4r1n09` (llave `~/.ssh/id_ed25519_personal`) |
| Correo en commits | `marin.edmh@icloud.com` (vía `includeIf` en `~/.gitconfig`) |
| Stack | Docker Compose v2 (`docker compose`, sin `sudo`) |
| Servicios | `web` (gunicorn, 8989→8000), `celery`, `redis` |
| Base de datos | PostgreSQL 16.9 en `172.17.0.1:5432`, base `sepan_pos_market`, usuario `postgres` |
| Settings | `PuntoVenta.settings` |
| Python | 3.11 en la imagen (`python:3.11-slim`, Debian 13 trixie) |

### Comandos base

```bash
cd ~/Documents/Proyects/Personal/POS_Django

docker compose up -d                    # levantar
docker compose restart web              # aplicar cambios de código (gunicorn NO recarga)
docker compose logs web --tail 30       # ver arranque
docker compose exec web python manage.py <cmd>
docker compose exec web bash            # entrar al contenedor
```

`collectstatic` tarda ~40 s en cada arranque de `web`; el puerto responde después.

### Variables de entorno

`.env` (ignorado por git) define `NAME_PROJECT`, `DB_*`, `CELERY_BROKER_URL`.
Variables del compose: `SEED_DATA`, `WAIT_FOR_DB`, `STATIC_ROOT`, `GUNICORN_WORKERS`,
`DJANGO_SUPERUSER_USERNAME/PASSWORD/EMAIL`.

`NAME_PROJECT=SEPAN_POS_MARKET` → admin en `/sepan_pos_market_management/`.

---

## 2. Estado de git

```
origin/main    19b5351  Merge pull request #43 from M4r1n09/develop
origin/develop 34227a4  Merge remote-tracking branch 'origin/develop'
local develop  be74a40  test(ventas): cubre el flujo de venta y las regresiones B3-B5
local main     19b5351  (en sync con origin/main)
```

`main` local ya está nivelado con `origin/main`. `develop` va 6 commits por
delante de `origin/develop` y aún no se ha empujado.

**Acción pendiente:** `git push origin develop` cuando se revise la tanda.

### Commits relevantes de esta sesión

| Hash | Contenido |
|---|---|
| `f6de833` | handoff del 2026-12-30 |
| `85de61f` | B1+B2: `SECRET_KEY` del entorno, `DEBUG=False`, `ALLOWED_HOSTS` configurable |
| `7a2861a` | B5: `fecha_pedido` a `auto_now_add` + migración `0002` |
| `a65b70e` | B4: `handle_sale` con `transaction.atomic` |
| `e05c8bb` | B3: `/register/` restringido a sesiones autenticadas |
| `be74a40` | 12 tests del flujo de venta y regresiones B3–B5 |

### Commits previos

| Hash | Contenido |
|---|---|
| `2601ea5` | entrypoint con gunicorn y estáticos vía WhiteNoise |
| `96cb27d` | PostgreSQL + catálogos en el admin + siembra idempotente |
| `929afa3` | fix `ValueError` en informes sin ventas |
| `a8af3c9` | botón de salir fijo al fondo del sidebar |
| `34227a4` | merge develop→main y nivelación |

---

## 3. Lo que ya funciona (verificado)

Pruebas end-to-end contra PostgreSQL real con `django.test.Client`.

### Flujo feliz

| Paso | Resultado |
|---|---|
| Login | OK |
| Apertura de caja $500 | `Caja abierta con éxito` |
| Venta mixta (2 pza + 0.5 kg) | `Venta guardada exitosamente`, cambio $47.00 |
| Stock pieza | 24 → 22 |
| Stock granel | 30 000 → 29 999.50 |
| `Venta` / `ProductoVenta` / `Movimientos` | 1 / 2 / 1 con montos correctos |
| Corte $553 | `Corte satisfactorio`, diferencia $0.00 |

### Casos borde

| Caso | Comportamiento |
|---|---|
| Venta sin caja | 302 → `/ventas/caja/apertura/` |
| Corte sin caja | `No hay caja para el día` |
| Doble apertura | `Ya hay una caja abierta para hoy` |
| Pago insuficiente | `El pago es menor al total de la venta` |
| Stock insuficiente | `No hay suficiente stock de <producto>` |
| Producto inexistente | `Ocurrió un error inesperado` (mensaje pobre) |
| Venta con total 0 | **se guarda** (defecto) |
| Monto inválido / vacío | rechazado |
| Stock negativo | rechazado |
| Cajón sin hardware | JSON de error, no 500 |

### Rutas (todas 200)

`/dashboard/`, `/dashboard/ventas/`, `/dashboard/Usuarios/`, `/dashboard/informes/`,
`/dashboard/proveedores/`, `/dashboard/productos/`, `/ventas/nueva/`,
`/ventas/caja/apertura/`, `/ventas/caja/corte`, `/productos/search/?q=`.

### Admin

`Categoria`, `Subcategoria` y `Marca` registrados y visibles con iconos Jazzmin.
Listados responden 200 con sus 5 filas sembradas.

---

## 4. Bloqueantes cerrados (B1–B5)

Los cinco están corregidos, commiteados y cubiertos por tests. Se dejan
documentados con su causa para que no se reintroduzcan.

### B1. `DEBUG = True` y `SECRET_KEY` hardcodeada
`PuntoVenta/settings.py:32,35`. Exponía trazas y permitía falsificar sesiones.
**Fix aplicado:** `SECRET_KEY = env("SECRET_KEY")` (falla al arrancar si falta),
`DEBUG = env.bool("DEBUG", default=False)`. **Cerrado en `85de61f`.**

### B2. `ALLOWED_HOSTS = []`
`PuntoVenta/settings.py:37`. Solo aceptaba localhost; cualquier acceso por IP de LAN
fallaba con `DisallowedHost`.
**Fix aplicado:** `env.list("ALLOWED_HOSTS", default=["localhost", "127.0.0.1"])`,
con la IP de la tienda en `.env`. **Cerrado en `85de61f`.**

### B3. `/register/` abierto sin autenticación
`ventas/views.py:544`. Cualquiera en la red podía crearse un usuario con rol **Manager**
y quedaba con sesión iniciada en la misma petición.
**Fix aplicado:** `@user_is_not_employee` (login + rol distinto de Empleado) y, si ya
hay sesión, la vista redirige a `/dashboard/Usuarios/` sin cambiar de usuario.
**Cerrado en `e05c8bb`.**

### B4. `handle_sale` sin `transaction.atomic`
`ventas/views.py:159`. Creaba `medio_pago` → `Venta` → descontaba stock sin transacción.
**Fix aplicado:** `@transaction.atomic` en `handle_sale` y se eliminó el `try/except`
local que se tragaba la excepción de `Movimientos` y habría commiteado la venta parcial.
**Cerrado en `a65b70e`.**

### B5. `Venta.fecha_pedido = auto_now=True`
`ventas/models.py:156`. Re-guardar una venta movía su fecha y la sacaba del día/semana
del corte y los reportes.
**Fix aplicado:** `auto_now_add=True` + migración `ventas/0002_alter_venta_fecha_pedido.py`.
**Cerrado en `7a2861a`.**

---

## 5. Hallazgos medios pendientes

- **Zona horaria naive** en `ReporteVentas.__init__` (`ventas/utils.py:118`):
  `datetime.now()` sin `make_aware` con `USE_TZ=True`. Desvía cortes de día y semana
  por el offset de `America/Mexico_City`. Emite `RuntimeWarning` en cada request.
  Nota: `_today()` en `views.py` sí usa `pytz`, así que el bug está localizado.
- **Venta con total 0** se sigue persistiendo: basura y conteos descuadrados.
- **`PORT_CASH_REGISTER = "/dev/ttyS7"`** hardcodeado (`settings.py:190`). En tienda
  suele ser `/dev/ttyUSB0`; mapear el dispositivo al contenedor o hacerlo configurable.
- **Bind mount `./:/app`** en el compose: en producción usar solo la imagen.

Resuelto: los tests ya existen (`ventas/tests.py`, 12 casos).

## 6. Menores

- `company.updated_at = auto_now_add=True` (`models.py:42`), debería ser `auto_now`.
- El contenedor corre como `root`.
- Sin estrategia de respaldo de la base.
- `celery` no tiene tareas registradas (`[tasks]` vacío).

---

## 7. Residuos de prueba: limpiados

Las 2 ventas con total 0 y los `medio_pago` huérfanos se eliminaron con
confirmación explícita del usuario.

Estado actual de tablas: `Venta=0`, `medio_pago=0`, `Movimientos=0`, `Caja=0`,
`ProductoVenta=0`, `CustomUser=2` (`tmp_root` con `role=""`, `admin_tonal` con
`role="Manager"`).

---

## 8. Siguiente paso sugerido

1. `git push origin develop` y abrir PR hacia `main`.
2. Corregir la zona horaria naive de `ReporteVentas` (`ventas/utils.py:118`).
3. Rechazar ventas con total 0 en `handle_sale`.
4. Hacer configurable `PORT_CASH_REGISTER` y mapear el dispositivo al contenedor.
5. Probar en la tienda con el hardware real (cajón, impresora, lector).
6. Quitar el bind mount `./:/app` del compose de producción.

## 8.1 Manual de usuario

`docs/MANUAL_USUARIO.md` cubre acceso, roles, apertura de caja, cobro por pieza
y granel, medios de pago, corte, informes, usuarios, productos y preguntas
frecuentes. Escrito contra el flujo ya verificado por los tests.

## 9. Notas de operación

- **gunicorn no recarga código.** Tras editar `.py` o plantillas: `docker compose restart web`.
  Para desarrollo con autoreload, descomentar `command: python manage.py runserver 0.0.0.0:8000`
  en `docker-compose.yml`.
- **CSS/JS**: requieren `collectstatic` (lo hace el entrypoint al arrancar).
- **Siembra**: `SEED_DATA=1 docker compose up -d` crea company, 5 categorías,
  5 subcategorías, 5 marcas, 5 productos por pieza y 2 a granel. Idempotente.
- **Superusuario**: `createsuperuser` interactivo pide `role`; con `--noinput` queda vacío
  y el usuario no aparece en `/dashboard/Usuarios/`. Usar `seed_data` con
  `DJANGO_SUPERUSER_*` para que fije `role="Manager"`.
- **`db.sqlite3`** sigue en disco (237 KB) pero nada lo lee; es seguro borrarlo.
