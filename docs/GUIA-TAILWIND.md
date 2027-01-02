# GUIA-TAILWIND — Patrón de migración a Tailwind en SEPAN_POS_MARKET

- **Estado:** Vigente
- **Fecha:** 2027-01-01
- **Contexto del repo:** `POS_Django` (SEPAN_POS_MARKET), rama `develop`
- **Relacionado:** `docs/PLAN-001-tailwind-offline.md`, `docs/DISENO-001-propuesta-visual.md`

Esta guía fija cómo se escribe una plantilla con Tailwind en este proyecto y qué
no se hace. Nace de la fase 0.2 (`login.html`) y de la fase 0.3
(`cash_register.html`, `ticket.html`).

---

## 1. Reglas que no se negocian

| Regla | Motivo |
|---|---|
| Nunca cargar `https://cdn.tailwindcss.com` ni ningún CDN | La tienda no tiene internet |
| Nunca instalar Tailwind por npm ni requerir Node | El CLI standalone vive en `tools/tailwind/` y en la imagen |
| El CSS compilado se versiona | `ventas/static/css/tailwind.css` y `ventas/static/css/tailwind-pdf.css` |
| Sin preflight mientras Bootstrap siga en pie | El reset de Tailwind rompe botones, inputs y márgenes de Bootstrap |
| No tocar `base.html` ni las librerías ajenas (Bootstrap JS, SweetAlert2, Toastify) | Se retiran en la fase 0.5, no antes |
| Tras editar una plantilla o `input.css`: compilar y reiniciar `web` | Gunicorn no recarga código y las clases nuevas no existen hasta compilar |

Comandos:

```bash
./scripts/build-css.sh            # compila tailwind.css y tailwind-pdf.css
./scripts/build-css.sh --watch    # recompila ambos CSS al guardar (--watch=always)
docker compose restart web        # aplica plantillas y CSS
```

---

## 2. Tokens del sistema de diseño

Se declaran una sola vez con `@theme` en `assets/css/input.css`. Tailwind
genera las utilidades a partir de ellos; no se escriben colores ni sombras a
mano en las plantillas.

| Token (`@theme`) | Utilidades que genera | Uso |
|---|---|---|
| `--color-page` | `bg-page` | Fondo de la aplicación |
| `--color-card` | `bg-card` | Tarjetas y tablas |
| `--color-sidebar` | `bg-sidebar` | Barra lateral y respaldo del login |
| `--color-sidebar-hover` | `bg-sidebar-hover` | Hover de ítem del menú |
| `--color-line` | `border-line` | Bordes de 1 px |
| `--color-ink` | `text-ink`, `border-ink`, `bg-ink` | Títulos y cifras |
| `--color-ink-soft` | `text-ink-soft` | Etiquetas y subtítulos |
| `--color-ink-muted` | `text-ink-muted` | Metadatos y placeholders |
| `--color-accent` | `bg-accent`, `text-accent`, `border-accent` | CTA, ítem activo, éxito |
| `--color-accent-strong` | `bg-accent-strong`, `text-accent-strong` | Hover y texto sobre claro |
| `--color-danger` | `text-danger`, `border-danger`, `bg-danger` | Errores, faltantes, salidas |
| `--color-warning` | `text-warning` | Avisos |
| `--color-info` | `text-info` | Enlaces e información |
| `--font-sans` | `font-sans` | Inter con respaldo del sistema |
| `--radius-field` | `rounded-field` | Inputs y botones (8 px) |
| `--radius-card` | `rounded-card` | Tarjetas (12 px) |
| `--shadow-card` | `shadow-card` | Sombra única de tarjeta |

Los tamaños de texto de las plantillas migradas usan valores arbitrarios
(`text-[12px]`, `text-[22px]`) porque el mockup manda; el color, el radio, la
sombra y la tipografía salen siempre de un token.

### 2.1 Utilidades propias (`@utility`)

Se crean solo cuando un patrón se repite o necesita una propiedad que Tailwind
no cubre con un token. Viven en `assets/css/input.css` y se nombran en
minúsculas con guion.

| Utilidad | Qué hace | Dónde se usa |
|---|---|---|
| `money` | `tabular-nums` y alineación a la derecha | Cifras de ticket y tablas |
| `rule-dashed` | Línea superior punteada con `--color-ink` | Separadores del ticket |
| `login-backdrop` | Fondo fotográfico del login con respaldo en color | `login.html` |

Regla: si una utilidad de Tailwind ya existe, no se crea una propia. Si el
patrón aparece una sola vez, se usan utilidades sueltas.

### 2.2 `box-sizing` acotado

El login, la caja registradora y el ticket no cargan Bootstrap, así que no
tienen el `box-sizing: border-box` global. Cada plantilla lleva una clase raíz
(`login-page`, `cash-page`, `ticket-page`) y `input.css` acota el `box-sizing`
a esa clase y a sus descendientes. Una plantilla nueva sin Bootstrap añade su
clase a esa lista.

---

## 3. Plantilla independiente (no extiende `base.html`)

Es el patrón de `login.html`, `cash_register.html` y `ticket.html`.

```html
{% load static %}
<!DOCTYPE html>
<html lang="es">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>…</title>
    <link rel="icon" type="image/svg+xml" href="{% static 'index/img/logo_empresarial_.svg' %}" />
    <link rel="stylesheet" href="{% static 'css/tailwind.css' %}" />
  </head>
  <body class="cash-page m-0 min-h-screen bg-page font-sans text-ink antialiased">
    …
  </body>
</html>
```

Puntos del patrón:

- Carga solo `css/tailwind.css`; no Bootstrap, no AdminLTE, no `style_login.css`.
- `m-0` en `body` porque sin preflight el margen del navegador sigue ahí.
- La clase raíz (`cash-page`) activa el `box-sizing` acotado.
- Los iconos son SVG en línea con `stroke="currentColor"` y `aria-hidden="true"`;
  no se añaden fuentes de iconos nuevas.
- Los estados que cambia JavaScript usan cadenas de clase completas y literales
  (`"border-accent/30 bg-emerald-50 …"`), nunca `bg-${color}`, para que Tailwind
  las detecte al escanear.

---

## 4. Plantilla que extiende `base.html`

`base.html` ya carga `css/tailwind.css` después de Bootstrap. Por tanto:

- No se añade otro `<link>` a Tailwind.
- Las clases nuevas se escriben con utilidades de Tailwind y tokens.
- No se usan clases de Bootstrap en código nuevo (`container`, `row`, `col-*`,
  `btn`, `card`, `text-dark`, `data-bs-*`).
- No se activa preflight ni se tocan los CSS de Bootstrap.

---

## 5. Plantilla para PDF (WeasyPrint)

`ticket.html` se renderiza a PDF con WeasyPrint 65, no en el navegador. Ese
motor no entiende las capas `@layer` ni el selector `:host` que emite Tailwind
v4, así que el CSS web no sirve tal cual.

Por eso `./scripts/build-css.sh` genera dos artefactos desde el mismo
`input.css`:

| Archivo | Consumidor | Particularidad |
|---|---|---|
| `ventas/static/css/tailwind.css` | Navegador | Capas `@layer` normales |
| `ventas/static/css/tailwind-pdf.css` | WeasyPrint | Sin `@layer`, sin `:host`; tokens y valores `--tw-*` bajo `:root` |

`scripts/build-css-pdf.py` deriva la variante PDF del CSS compilado: deshace las
capas, pasa `:root,:host` a `:root` y mueve los valores iniciales de la capa
`properties` a `:root`. En `--watch`, el script vigila el CSS recién compilado y
vuelve a derivar `tailwind-pdf.css` cada vez que cambia.

La vista pasa el archivo directamente a WeasyPrint:

```python
css_url = os.path.join(
    settings.BASE_DIR, "ventas", "static", "css", "tailwind-pdf.css"
)
HTML(string=html_template, base_url=request.build_absolute_uri()).write_pdf(
    target=response, font_config=font_config, stylesheets=[CSS(filename=css_url)]
)
```

Reglas del ticket:

- La plantilla no lleva `<link>` a Tailwind; el CSS entra por `stylesheets`.
- El único `<style>` admitido es el `@page` (tamaño 58 mm y márgenes).
- `font-mono` para alinear columnas en la impresora térmica.
- `rule-dashed` para los separadores; `border-t border-ink` para la línea del
  total (los valores `--tw-*` ya están definidos en `:root`).
- `money` en las cifras para alinearlas a la derecha.

---

## 6. Qué no usar

| No usar | Por qué |
|---|---|
| `https://cdn.tailwindcss.com` | Sin internet en tienda; prohibido por `AGENTS.md` |
| `npm`, `node_modules`, PostCSS | El proyecto no tiene pipeline de Node |
| Preflight (`@import "tailwindcss/preflight.css"`) | Rompe Bootstrap mientras conviva |
| `@apply` con clases de Bootstrap | Mezcla dos sistemas y oculta la dependencia |
| Estilos inline (`style="…"`) | Salvo `@page` en el ticket; todo lo demás va por utilidades o tokens |
| Clases construidas en JavaScript (`bg-${color}`) | Tailwind no las detecta y no se generan |
| `--content` con rutas fuera del proyecto | Impide que se emitan las utilidades de token |
| Migrar `base.html`, SweetAlert2, Toastify o Bootstrap JS | Son de la fase 0.5 |
| Colores o sombras escritos a mano | Deben salir de los tokens de `input.css` |

---

## 7. Flujo de trabajo

1. Editar la plantilla (y `assets/css/input.css` si hace falta un token o una
   utilidad propia).
2. Compilar: `./scripts/build-css.sh`.
3. Comprobar que las clases nuevas están en el CSS:
   `grep -o '\.bg-accent{[^}]*}' ventas/static/css/tailwind.css`.
4. Reiniciar: `docker compose restart web` (tarda ~40 s por `collectstatic`).
5. Verificar la respuesta renderizada y, si es pantalla, abrirla en el navegador.
6. Ejecutar la verificación obligatoria:

```bash
docker compose exec -T web python manage.py check
docker compose exec -T web python manage.py test ventas
curl -s -o /dev/null -w '%{http_code}\n' http://localhost:8989/static/css/tailwind.css
```

---

## 8. Checklist de una plantilla migrada

- [ ] No queda ninguna referencia a `cdn.tailwindcss.com` en la plantilla.
- [ ] No quedan clases de Bootstrap ni `data-bs-*`.
- [ ] Carga `css/tailwind.css` (o el CSS entra por `stylesheets` si es PDF).
- [ ] Usa tokens para color, radio, sombra y tipografía.
- [ ] Tiene clase raíz de página si no carga Bootstrap.
- [ ] `./scripts/build-css.sh` se ejecutó y el CSS versionado cambió.
- [ ] `manage.py check` sin avisos y los 15 tests de `ventas` en verde.
- [ ] La respuesta renderizada se revisó (HTTP 200 y sin CDN en el HTML).

---

## 9. Estado de la migración

| Fase | Plantillas | Estado |
|---|---|---|
| 0.1 | Terreno: binario, tokens, `build-css.sh`, carga en `base.html` | Cerrada en `01d0fc1` |
| 0.2 | `login.html` | Cerrada en `56475fe` |
| 0.3 | `cash_register.html`, `ticket.html`, esta guía | Cerrada en el árbol de trabajo |
| 0.4 | Resto por orden de riesgo (ver `PLAN-001` sección 4) | Pendiente |
| 0.5 | Retirada de Bootstrap y activación de preflight | Pendiente |
