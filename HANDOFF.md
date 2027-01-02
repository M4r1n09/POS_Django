# Handoff — SEPAN_POS_MARKET (POS_Django)

**Fecha:** 2027-01-01
**Rama de trabajo:** `develop`
**Estado:** bloqueantes B1–B5 cerrados y con tests. Tailwind v4 integrado offline. Fases 0.2 (login) y 0.3 (`cash_register.html`, `ticket.html`, guía) terminadas; la 0.3 sin commit.
**Objetivo inmediato:** commitear la fase 0.3 y avanzar a la fase 0.4 (resto de plantillas por orden de riesgo).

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
origin/develop d0cb623  docs: agrega AGENTS.md con la regla de commits
local develop  56475fe  feat(auth): migrar login a Tailwind CSS local (fase 0.2)
local main     19b5351  (en sync con origin/main)
```

`main` local está nivelado con `origin/main`. `develop` va **1 commit por delante**
de `origin/develop` (`56475fe`, fase 0.2); el push de ese commit está pendiente.

**Cambios sin commit (fase 0.3):** `assets/css/input.css`, `scripts/build-css.sh`,
`scripts/build-css-pdf.py` (nuevo), `ventas/static/css/tailwind.css`,
`ventas/static/css/tailwind-pdf.css` (nuevo),
`ventas/templates/caja/cash_register.html`, `ventas/templates/ventas/ticket.html`,
`ventas/views.py`, `docs/GUIA-TAILWIND.md` (nuevo) y `HANDOFF.md`.

`docs/pos/` (5.4 MB de mockups) ya está versionado en `c06d550`.

### Commits relevantes de esta sesión

| Hash | Contenido |
|---|---|
| `f6de833` | handoff del 2026-12-30 |
| `85de61f` | B1+B2: `SECRET_KEY` del entorno, `DEBUG=False`, `ALLOWED_HOSTS` configurable |
| `7a2861a` | B5: `fecha_pedido` a `auto_now_add` + migración `0002` |
| `a65b70e` | B4: `handle_sale` con `transaction.atomic` |
| `e05c8bb` | B3: `/register/` restringido a sesiones autenticadas |
| `be74a40` | 12 tests del flujo de venta y regresiones B3–B5 |
| `88b445c` | manual de usuario y handoff actualizado |
| `9cf0bd7` | superusuarios fuera de la pantalla de Usuarios |
| `2f4b269` | tarjetas de Backup e ítem Información ocultos |
| `01d0fc1` | Tailwind v4 offline + propuesta visual, ADR de CRM y plan de migración |
| `c06d550` | handoff al 2026-12-31 y `docs/pos/` versionado |
| `d0cb623` | `AGENTS.md` con la regla de commits |
| `56475fe` | fase 0.2: login migrado a Tailwind local y redirecciones de autenticación |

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

### Rutas

`/dashboard/`, `/dashboard/ventas/`, `/dashboard/Usuarios/`, `/dashboard/informes/`,
`/dashboard/proveedores/`, `/dashboard/productos/`, `/ventas/caja/apertura/`,
`/ventas/caja/corte`, `/productos/search/?q=` responden 200.
`/ventas/nueva/` responde 302 a la apertura de caja cuando no hay caja abierta,
que es el comportamiento correcto.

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

Resuelto: los tests ya existen (`ventas/tests.py`, 15 casos).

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

1. Commitear la fase 0.3 (ver 8.4).
2. Fase 0.4 de Tailwind: resto de plantillas por orden de riesgo (ver `PLAN-001` sección 4).
3. Corregir la zona horaria naive de `ReporteVentas` (`ventas/utils.py:118`).
4. Rechazar ventas con total 0 en `handle_sale`.
5. Hacer configurable `PORT_CASH_REGISTER` y mapear el dispositivo al contenedor.
6. Probar en la tienda con el hardware real (cajón, impresora, lector).
7. Quitar el bind mount `./:/app` del compose de producción.
8. Decidir el futuro de `export_pdf_view` (ver 8.4): sigue sin URL y con
   desajustes de modelo previos.

## 8.1 Tailwind v4 offline (integrado en `01d0fc1`)

El sistema final vive en una máquina **sin internet**, así que no se usa CDN ni
npm en ningún punto. Se usa el CLI standalone, que no requiere Node.

| Archivo | Función |
|---|---|
| `tools/tailwind/tailwindcss` | Binario v4.3.5 linux-x64, 104 MB, **ignorado por git** |
| `tools/tailwind/VERSION` | Versión, arquitectura, sha256, tamaño y origen |
| `Dockerfile` | Descarga el binario con `ARG` de versión y checksum; falla si no coincide |
| `.dockerignore` | Excluye el binario del contexto de build |
| `assets/css/input.css` | Tokens de `DISENO-001` con `@theme`, **sin preflight** |
| `scripts/build-css.sh` | Compila `tailwind.css` y deriva `tailwind-pdf.css`; resuelve el binario en `tools/tailwind/` o en `PATH` |
| `scripts/build-css-pdf.py` | Deriva la variante PDF: sin `@layer`, sin `:host`, `--tw-*` en `:root` |
| `ventas/static/css/tailwind.css` | CSS compilado para navegador, 34,001 bytes, versionado |
| `ventas/static/css/tailwind-pdf.css` | CSS compilado para WeasyPrint, 33,790 bytes, versionado |
| `ventas/templates/base.html` | Carga `css/tailwind.css` después de Bootstrap |

```bash
./scripts/build-css.sh            # compila una vez, minificado
./scripts/build-css.sh --watch    # recompila al guardar
```

**Sin preflight a propósito.** El reset de Tailwind rompe botones, inputs y
márgenes de Bootstrap. Se activa en la fase 0.5, cuando no quede ninguna clase
de Bootstrap en las plantillas. Ver `docs/PLAN-001-tailwind-offline.md`.

**Trampa conocida:** pasar `--content` con una ruta fuera del proyecto hace que
Tailwind no emita las utilidades de token cuando el binario vive dentro del
repo. El script usa `--cwd` y el escaneo automático, que sí funciona.

**Consecuencia:** el build de la imagen necesita internet para descargar el
binario. El despliegue en tienda no, porque la imagen se transporta construida.

## 8.2 Documentos de diseño

| Archivo | Contenido |
|---|---|
| `docs/MANUAL_USUARIO.md` | Flujo diario de tienda, roles, caja, cobro, corte, informes |
| `docs/ADR-001-arquitectura-crm.md` | Estrategia incremental para integrar un CRM |
| `docs/DISENO-001-propuesta-visual.md` | Tokens, componentes, brecha por pantalla, Bootstrap vs Tailwind |
| `docs/PLAN-001-tailwind-offline.md` | Ruta de migración a Tailwind sin internet |
| `docs/GUIA-TAILWIND.md` | Patrón replicable: tokens, utilidades propias, plantillas web y PDF, qué no usar |
| `docs/pos/` | 8 mockups objetivo + 2 de login (5.4 MB, versionado en `c06d550`) |

## 8.3 Fase 0.2 — login migrado (cerrada en `56475fe`)

`login.html` quedó migrado a Tailwind con el diseño de `docs/pos/login_user.jpeg`
y ya no carga Bootstrap ni `style_login.css`. Verificado: 15 tests en verde y
`manage.py check` sin avisos.

| Archivo | Cambio |
|---|---|
| `ventas/templates/autorizacion/login.html` | Reescrito con Tailwind y el mockup |
| `assets/css/input.css` | `box-sizing` acotado a `.login-page` y utilidad `login-backdrop` |
| `ventas/static/css/tailwind.css` | Recompilado (32,694 bytes) |
| `ventas/static/index/img/login_bg.jpg` | Fondo nuevo (sin trackear) |
| `PuntoVenta/settings.py` | `LOGIN_URL = "login"` |
| `ventas/views.py` | `user_login` respeta `next` validado y conserva el usuario escrito |

Desviaciones respecto al mockup: la marca es **SEPAN POS**, hay una sola terminal
(no selector real), la pestaña **Selección Rápida** es informativa y los
periféricos muestran **N/D**.

Quedan sin uso `ventas/static/index/css/style_login.css` y
`ventas/static/index/img/background_login.jpg`; se pueden borrar cuando el
usuario lo confirme.

## 8.4 Fase 0.3 — patrón replicable (sin commit)

`cash_register.html` ya no carga el CDN de Tailwind y usa el CSS local;
`ticket.html` quedó migrado de Bootstrap a utilidades de Tailwind para el PDF
térmico de 58 mm; `docs/GUIA-TAILWIND.md` documenta el patrón. Verificado: 15
tests en verde, `manage.py check` sin avisos, `/prueba-cash/` responde 200 sin
CDN y el PDF del ticket se genera con los estilos aplicados.

| Archivo | Cambio |
|---|---|
| `ventas/templates/caja/cash_register.html` | Reescrito con Tailwind local, sin CDN y con `{% csrf_token %}` |
| `ventas/templates/ventas/ticket.html` | Migrado a utilidades de Tailwind; `@page` de 58 mm; `font-mono`, `money`, `rule-dashed` |
| `assets/css/input.css` | `box-sizing` acotado a `.cash-page` y `.ticket-page`; utilidad `rule-dashed` |
| `scripts/build-css.sh` | Genera también `tailwind-pdf.css` (también en `--watch`, con `--watch=always`) |
| `scripts/build-css-pdf.py` | Nuevo: deriva la variante PDF sin `@layer` ni `:host` |
| `ventas/static/css/tailwind.css` | Recompilado (34,001 bytes) |
| `ventas/static/css/tailwind-pdf.css` | Nuevo, compilado para WeasyPrint (33,790 bytes) |
| `ventas/views.py` | `export_pdf_view` usa `ventas/ticket.html` y `tailwind-pdf.css` |
| `docs/GUIA-TAILWIND.md` | Nuevo: patrón replicable |

Hallazgo: WeasyPrint 65.1 no soporta `@layer` (llegó en 67.0), ni `:host`, ni
`@supports`; por eso el CSS web no sirve para el PDF y se genera una variante
sin capas. `build-css.sh` la regenera en cada compilación.

`--watch` verificado en copia temporal aislada con PTY y stdin abierto: al
añadir una utilidad nueva a una plantilla se regeneran `tailwind.css` y
`tailwind-pdf.css` (este último sin `@layer`). El binario se lanza en segundo
plano, así que bash le asigna `stdin=/dev/null` y Tailwind v4 sale con código 0
al cerrarse stdin (el «Polling for changes…» de 2 s no prueba nada); por eso el
script usa `--watch=always`, que sigue vigilando con stdin cerrado. El proceso
permanece vivo hasta Ctrl+C/SIGTERM y el `trap EXIT` mata al hijo.

La plantilla anterior de `cash_register.html` no incluía `{% csrf_token %}` ni
`ensure_csrf_cookie`, así que un cliente sin cookie `csrftoken` previa recibía
403 en el POST. Ahora el token va en un `<input>` oculto y el JS lo envía en
`X-CSRFToken`; verificado con `Client(enforce_csrf_checks=True)`: con token 200
(JSON de error de puerto serie sin hardware), sin token 403.

`export_pdf_view` sigue sin URL (comentada en `ventas/urls.py`) y conserva
desajustes previos: filtra `ProductoVenta` por `egreso` (el campo es `venta`),
pasa `empresa` como cadena y la plantilla usa `i.subtotal`/`i.iva`, que no
existen en el modelo. Solo se corrigieron la ruta de la plantilla y la del CSS
para que, cuando se reactive, use la plantilla y el CSS migrados.

## 9. Notas de operación

- **gunicorn no recarga código.** Tras editar `.py` o plantillas: `docker compose restart web`.
  Para desarrollo con autoreload, descomentar `command: python manage.py runserver 0.0.0.0:8000`
  en `docker-compose.yml`.
- **CSS/JS**: requieren `collectstatic` (lo hace el entrypoint al arrancar).
- **Tailwind**: tras editar plantillas o `assets/css/input.css`, ejecutar
  `./scripts/build-css.sh` y luego `docker compose restart web`. El script genera
  `ventas/static/css/tailwind.css` (navegador) y `ventas/static/css/tailwind-pdf.css`
  (WeasyPrint, sin `@layer` ni `:host`); sin recompilar, las clases nuevas no
  existen. `--watch` usa `--watch=always` (el binario va en segundo plano con
  stdin cerrado) y regenera ambos CSS al guardar. Dentro del contenedor el binario está en `/usr/local/bin/tailwindcss`;
  en el host, en `tools/tailwind/` (ignorado por git). El patrón está en
  `docs/GUIA-TAILWIND.md`.
- **Siembra**: `SEED_DATA=1 docker compose up -d` crea company, 5 categorías,
  5 subcategorías, 5 marcas, 5 productos por pieza y 2 a granel. Idempotente.
- **Superusuario**: `createsuperuser` interactivo pide `role`; con `--noinput` queda vacío
  y el usuario no aparece en `/dashboard/Usuarios/`. Usar `seed_data` con
  `DJANGO_SUPERUSER_*` para que fije `role="Manager"`.
- **`db.sqlite3`** sigue en disco (237 KB) pero nada lo lee; es seguro borrarlo.
