# Handoff — SEPAN_POS_MARKET (POS_Django)

**Fecha:** 2026-12-30
**Rama de trabajo:** `develop`
**Estado:** flujo de venta verificado end-to-end. Bloqueantes de producción pendientes.
**Objetivo inmediato:** cerrar bloqueantes y luego escribir el manual de usuario.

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
local develop  34227a4  (en sync con origin/develop)
local main     34227a4  (behind 1 respecto a origin/main)
```

**Acción pendiente:** `git checkout main && git pull` para nivelar `main` local con `origin/main`.

Árbol de trabajo limpio. Sin cambios sin commitear.

### Commits relevantes de esta sesión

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

## 4. Bloqueantes antes de instalar en tienda

### B1. `DEBUG = True` y `SECRET_KEY` hardcodeada
`PuntoVenta/settings.py:32,35`. Expone trazas y permite falsificar sesiones.
**Fix:** leer de entorno con `env.bool("DEBUG", default=False)` y `env("SECRET_KEY")`.

### B2. `ALLOWED_HOSTS = []`
`PuntoVenta/settings.py:37`. Solo acepta localhost; cualquier acceso por IP de LAN
falla con `DisallowedHost`. Antes tenía la IP `192.168.249.189` y el merge la dejó vacía.
**Fix:** `env.list("ALLOWED_HOSTS", default=["localhost", "127.0.0.1"])`.

### B3. `/register/` abierto sin autenticación
`ventas/views.py:544`. Cualquiera en la red puede crearse un usuario con rol **Manager**.
**Fix:** `@login_required` + `@user_is_not_employee`, o eliminar la ruta.

### B4. `handle_sale` sin `transaction.atomic`
`ventas/views.py:159`. Crea `medio_pago` → `Venta` → descuenta stock sin transacción.
La validación previa evita huérfanos hoy, pero un fallo intermedio deja inconsistencias.
**Fix:** decorar `handle_sale` con `@transaction.atomic`.

### B5. `Venta.fecha_pedido = auto_now=True`
`ventas/models.py:156`. Re-guardar una venta mueve su fecha y la saca del día/semana
del corte y los reportes. **Fix:** `auto_now_add=True` + migración.

---

## 5. Hallazgos medios

- **Zona horaria naive** en `ReporteVentas.__init__` (`ventas/utils.py:118`):
  `datetime.now()` sin `make_aware` con `USE_TZ=True`. Desvía cortes de día y semana
  por el offset de `America/Mexico_City`. Emite `RuntimeWarning` en cada request.
- **Venta con total 0** se persiste: basura y conteos descuadrados.
- **`PORT_CASH_REGISTER = "/dev/ttyS7"`** hardcodeado (`settings.py:190`). En tienda
  suele ser `/dev/ttyUSB0`; mapear el dispositivo al contenedor o hacerlo configurable.
- **Cero tests**: `ventas/tests.py` tiene 3 líneas, 0 `def test`.
- **Bind mount `./:/app`** en el compose: en producción usar solo la imagen.

## 6. Menores

- `company.updated_at = auto_now_add=True` (`models.py:42`), debería ser `auto_now`.
- El contenedor corre como `root`.
- Sin estrategia de respaldo de la base.
- `celery` no tiene tareas registradas (`[tasks]` vacío).

---

## 7. Residuos de prueba en la base

Las pruebas dejaron **2 ventas con total 0** y **1 `medio_pago` huérfano**.
El gate bloqueó el borrado por ser irreversible y no estar pedido.

Para limpiar, pedir confirmación explícita y ejecutar:

```python
# dentro de: docker compose exec -T -e PYTHONPATH=/app -w /app web python
from ventas.models import Venta, medio_pago, ProductoVenta
for v in Venta.objects.filter(total=0):
    if ProductoVenta.objects.filter(venta=v).count() == 0:
        mp = v.tipo_pago
        v.delete()
        if mp and not Venta.objects.filter(tipo_pago=mp).exists():
            mp.delete()
```

Estado actual de tablas: `Venta=2`, `medio_pago=3`, `Movimientos=0`, `Caja=0`,
`ProductoVenta=0`, `CustomUser=2` (`tmp_root`, `admin_tonal`, ambos con `role=""`).

---

## 8. Siguiente paso sugerido

1. Nivelar `main` local: `git checkout main && git pull`.
2. Corregir B1–B5 en `develop`, un commit por bloqueante.
3. Añadir tests mínimos del flujo de venta (`ventas/tests.py`).
4. Limpiar residuos de prueba (requiere confirmación).
5. Escribir el manual de usuario con el flujo ya verificado.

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
