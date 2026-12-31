# PLAN-001 — Migración a Tailwind CSS en máquina offline

- **Estado:** Propuesto
- **Fecha:** 2026-12-31
- **Contexto del repo:** `POS_Django` (SEPAN_POS_MARKET), rama `develop` en `2f4b269`
- **Sustituye:** la decisión de la sección 6.4 de `DISENO-001-propuesta-visual.md`
- **Restricción dura:** el sistema final reside en una máquina **sin internet**

---

## 1. Decisión

Se adopta **Tailwind CSS v4 con el CLI standalone**, con el binario vendorizado en
el repositorio y el CSS compilado commiteado. En la máquina de tienda no se
ejecuta ningún build, no se instala Node y no se descarga nada.

Tres reglas que se derivan de la restricción offline:

1. **Nada de CDN.** Se elimina `https://cdn.tailwindcss.com` de
   `caja/cash_register.html:7`.
2. **Nada de `npm install` en producción.** El binario del CLI viaja en el repo.
3. **El CSS compilado se commitea.** `ventas/static/css/tailwind.css` es un
   artefacto versionado, igual que una migración.

## 2. Por qué el CLI standalone y no el paquete de npm

| Criterio | CLI standalone | Paquete npm |
|---|---|---|
| Requiere Node en la máquina | **No** | Sí |
| Requiere `node_modules` offline | No | Sí, hay que copiarlo entero |
| Instalación | Un binario ejecutable | `npm ci` con caché o vendor |
| Versión de Node 18 del host | Irrelevante | Tailwind v4 pide Node 20+ |
| Superficie de fallo en tienda | Ninguna, no se ejecuta | Alta |

El host tiene Node 18.19.1 y npm 9.2.0, insuficiente para Tailwind v4 por npm.
El CLI standalone evita el problema por completo.

Verificado por API de GitHub: la última versión es **v4.3.5** y publica los
assets `tailwindcss-linux-x64`, `tailwindcss-linux-arm64`,
`tailwindcss-linux-x64-musl` y `tailwindcss-linux-arm64-musl`.

### 2.1 Verificación ejecutada el 2026-12-31

| Comprobación | Resultado |
|---|---|
| Descarga del binario linux-x64 v4.3.5 | OK |
| `tailwindcss --help` | OK, reporta v4.3.5 |
| Tamaño del binario | **104 MB** |
| `sha256` | `e47695ce…84d6cc` (completo en `tools/tailwind/VERSION`) |
| Compilación de prueba | OK en 112 ms |
| Compilación del proyecto real | OK en 1–2 s |
| CSS resultante sin preflight | **24,493 bytes** |
| Utilidades de token (`bg-accent`, `text-ink`, `shadow-card`) | Generadas |
| CSS servido por gunicorn | 200, 24,493 bytes |
| Cargado en `base.html` tras Bootstrap | Confirmado en 3 plantillas |

Hallazgo menor: pasar `--content` con una ruta fuera del proyecto hace que
Tailwind no emita las utilidades de token cuando el binario vive dentro del
repo. El script usa `--cwd` y el escaneo automático del proyecto, que sí
funciona; no se usa `--content`.

## 3. Estructura de archivos propuesta

```
POS_Django/
├── tools/
│   └── tailwind/
│       ├── tailwindcss              # NO versionado (.gitignore), 104 MB
│       └── VERSION                  # version, arch, sha256, tamano, origen
├── assets/
│   └── css/
│       └── input.css                # @import + @theme, sin preflight
├── ventas/
│   └── static/
│       └── css/
│           └── tailwind.css         # SALIDA compilada, SI versionada
├── scripts/
│   └── build-css.sh                 # un comando, idempotente
├── Dockerfile                       # descarga y verifica el binario
└── .dockerignore                    # excluye el binario del contexto
```

El binario **no se versiona**. Se instala en la imagen Docker durante el build,
con verificacion de `sha256`, y queda en `/usr/local/bin/tailwindcss`. En el
host, `scripts/build-css.sh` lo busca primero en `tools/tailwind/` y, si no
esta, en el `PATH`.

`input.css` es la única fuente de verdad del sistema de diseño: los tokens de la
sección 3 de `DISENO-001` se declaran ahí con `@theme`, no en un
`tailwind.config.js`, porque Tailwind v4 usa configuración en CSS.

`scripts/build-css.sh` es idempotente y falla con mensaje claro si no encuentra
el binario en ninguno de los dos sitios.

## 4. Estrategia de convivencia con Bootstrap

Este es el punto de mayor riesgo técnico y hay que resolverlo en la fase 0, no
después.

Tailwind inyecta **preflight**, un reset de estilos base que rompe componentes de
Bootstrap: botones sin fondo, inputs sin borde, márgenes colapsados. Con 689
clases de Bootstrap y 61 componentes JS activos, un reset global deja la app
inservible de golpe.

Ruta recomendada, en tres pasos:

**Paso 1 — Tailwind sin preflight.** Se importan solo las capas de utilidades y
componentes, dejando el reset fuera mientras Bootstrap siga presente. Bootstrap
conserva su base y Tailwind aporta utilidades. Verificable: la app se ve igual
que hoy y las utilidades nuevas funcionan.

**Paso 2 — Migración por plantilla.** Se reescribe una plantilla a la vez con
utilidades de Tailwind, empezando por las de menos riesgo. Cada plantilla
migrada se verifica visualmente antes de pasar a la siguiente.

**Paso 3 — Retirada de Bootstrap.** Cuando no queden clases de Bootstrap, se
activa el preflight, se elimina `adminlte.min.css` (1.4 MB), `b4.css` (140 KB) y
`bootstrap.min.css`, y se sustituyen los 61 `data-bs-*` por componentes propios.

Orden de migración por carga de Bootstrap, de menor a mayor riesgo:

| Orden | Plantilla | Clases Bootstrap |
|---|---|---|
| 1 | `ventas_resumen.html` | 0 |
| 2 | `login.html`, `register.html` | 4 cada una |
| 3 | `cash_register.html` | 6 (ya usa Tailwind por CDN) |
| 4 | `ticket.html` | 11 |
| 5 | `corte_caja.html` | 13 |
| 6 | `detalles_venta.html` | 20 |
| 7 | `apertura_caja.html` | 22 |
| 8 | `ventas.html` | 26 |
| 9 | `staff.html` | 28 |
| 10 | `base.html` | 44 |
| 11 | `reportes.html` | 44 |
| 12 | `dashboard.html` | 52 |
| 13 | `empleados.html` | 74 |
| 14 | `proveedores.html` | 87 |
| 15 | `ventas_nueva.html` | 123 |
| 16 | `productos.html` | 158 |

`base.html` va en el puesto 10 a propósito: es el layout compartido, y tocarlo
antes de haber probado el patrón en plantillas sueltas multiplica el riesgo.

## 5. Componentes JS

Durante los pasos 1 y 2, Bootstrap JS se queda y los 61 `data-bs-*` siguen
funcionando. No se toca nada.

Para el paso 3 hay dos caminos:

| Opción | Peso | Coste |
|---|---|---|
| Alpine.js vendorizado | Un archivo, sin build | Bajo |
| JS propio en vanilla | 0 dependencias | Medio, hay que escribir modales y tooltips |

Se propone **Alpine.js vendorizado** en `ventas/static/lib/alpine/`, descargado
una vez y commiteado. Cubre modales, dropdowns y toggles con atributos
declarativos, sin pipeline de build y sin CDN.

## 6. Riesgos específicos de Tailwind

| Riesgo | Impacto | Mitigación |
|---|---|---|
| Preflight rompe Bootstrap | **Alto** | Importar sin preflight hasta el paso 3 |
| Clases construidas dinámicamente en JS (`bg-${color}`) no se detectan | Medio | Lista explícita de clases dinámicas en `input.css` |
| Purgado agresivo deja clases fuera | Medio | Compilar y revisar el CSS generado en cada build |
| Arquitectura del binario equivocada (x64 vs arm64) | Alto en tienda | Confirmar `uname -m` en la máquina destino antes de vendorizar |
| Binario de 100 MB en el repo | Bajo | Verificar tamaño real; si es grande, usar Git LFS o instalarlo en la imagen Docker |
| CSS compilado desactualizado respecto a las plantillas | Medio | `build-css.sh` en el `entrypoint.sh` de desarrollo, nunca en producción |

## 7. Ruta de inicio, paso a paso

### Estado al 2026-12-31

La fase 0.1 está **completada y verificada**. El binario se maneja con la
**opción 2**: fuera de git, instalado en la imagen Docker.

- `tools/tailwind/tailwindcss` — binario v4.3.5 linux-x64, 104 MB, ejecutable,
  **ignorado por git** (`.gitignore:81`).
- `tools/tailwind/VERSION` — versión, arquitectura, sha256, tamaño y origen.
  Sí se versiona.
- `Dockerfile` — descarga el binario, verifica `sha256` y lo deja en
  `/usr/local/bin/tailwindcss`.
- `.dockerignore` — excluye el binario del contexto de build.
- `assets/css/input.css` — tokens de `DISENO-001` sección 3, sin preflight.
- `scripts/build-css.sh` — busca el binario en `tools/tailwind/` o en el `PATH`.
- `ventas/static/css/tailwind.css` — 24,493 bytes, sí versionado.
- `base.html` — carga `css/tailwind.css` después de Bootstrap.

Consecuencia de la opción 2: **el build de la imagen necesita internet** para
descargar el binario. El despliegue en tienda no, porque la imagen se
transporta ya construida y el CSS compilado va en el repo.

### Fase 0.1 — Preparar el terreno (medio día)

1. Confirmar arquitectura de la máquina destino: `uname -m`.
2. Descargar el binario correspondiente y guardarlo en `tools/tailwind/`.
3. Anotar versión y `sha256sum` en `tools/tailwind/VERSION`.
4. Crear `assets/css/input.css` con los tokens de `DISENO-001` sección 3.
5. Crear `scripts/build-css.sh`.
6. Compilar y comprobar que `ventas/static/css/tailwind.css` se genera.
7. Cargar ese CSS en `base.html` **después** de Bootstrap.

Criterio de cierre: la app se ve idéntica a hoy y una clase de Tailwind aplicada
a mano en una plantilla surte efecto.

### Fase 0.2 — Plantilla piloto (medio día)

Migrar `login.html` completa a Tailwind, sin preflight, con el diseño de
`docs/pos/login_user.jpeg`. Es la plantilla de menor riesgo con carga real.

Criterio de cierre: el login se ve como el mockup, autentica igual y los tests
siguen en verde.

### Fase 0.3 — Patrón replicable (1 día)

Migrar `cash_register.html` quitando el CDN, y `ticket.html`. Documentar el
patrón en `docs/GUIA-TAILWIND.md`: cómo se declaran tokens, cómo se nombran los
componentes y qué no usar.

Criterio de cierre: tres plantillas migradas, cero CDN, guía escrita.

### Fase 0.4 — Resto por orden de riesgo (5–7 días)

Seguir la tabla de la sección 4, de la 4 a la 16.

### Fase 0.5 — Retirada de Bootstrap (2 días)

Activar preflight, eliminar los tres CSS de Bootstrap, sustituir los 61
`data-bs-*` por Alpine y borrar `adminlte.min.js`.

Criterio de cierre: `grep -r "data-bs-" ventas/templates` devuelve cero.

## 8. Comandos de referencia

Compilar una vez:

```bash
./tools/tailwind/tailwindcss \
  -i assets/css/input.css \
  -o ventas/static/css/tailwind.css \
  --minify
```

Modo vigilancia durante el desarrollo:

```bash
./tools/tailwind/tailwindcss \
  -i assets/css/input.css \
  -o ventas/static/css/tailwind.css \
  --watch
```

Verificar que el CSS generado contiene las clases esperadas:

```bash
grep -c "kpi-card" ventas/static/css/tailwind.css
```

## 9. Qué NO se hace

- No se instala Node en la máquina de tienda.
- No se usa el CDN de Tailwind en ninguna plantilla.
- No se ejecuta el build dentro del contenedor de producción.
- No se migran las 16 plantillas de golpe.
- No se activa preflight mientras Bootstrap siga en pie.

## 10. Referencias

- `DISENO-001-propuesta-visual.md` — tokens, componentes y brecha por pantalla.
- `DISENO-001-propuesta-visual.md` sección 6 — comparativa Bootstrap vs Tailwind.
- `ventas/templates/caja/cash_register.html:7` — CDN a eliminar.
- `ventas/templates/base.html` — orden de carga de CSS.
- `docs/pos/` — mockups objetivo.
