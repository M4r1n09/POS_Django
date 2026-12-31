# DISEÑO-001 — Propuesta visual y de experiencia

- **Estado:** Propuesto
- **Fecha:** 2026-12-30
- **Contexto del repo:** `POS_Django` (SEPAN_POS_MARKET), rama `develop` en `2f4b269`
- **Fuente:** los 8 mockups de `docs/pos/`
- **Relacionado:** `ADR-001-arquitectura-crm.md` (pendiente para después)

---

## 1. Resumen ejecutivo

Los mockups de `docs/pos/` definen un objetivo claro: convertir el POS actual,
que funciona pero se ve como un panel administrativo genérico, en una
herramienta de mostrador con jerarquía visual, atajos de teclado y densidad de
información pensada para operar rápido.

La brecha no es solo estética. Tres de las ocho pantallas de los mockups
(**Clientes**, **Proveedores** y **Configuración**) no existen como entidad en
el sistema: no hay modelo de datos detrás. Otras dos (**Caja/Turno** y
**Reportes**) existen pero con la mitad de la funcionalidad representada.

Por eso la propuesta se divide en un sistema de diseño reutilizable y luego
fases por pantalla, ordenadas por valor operativo y por dependencia de modelo.

## 2. Mockups revisados

| # | Archivo | Pantalla | Existe hoy | Brecha principal |
|---|---|---|---|---|
| 1 | `POS.jpeg` | Ventas / caja | Parcial | Layout de 3 columnas y panel de ticket |
| 2 | `Pos - Cajero.jpeg` | Ventas / cajero | Parcial | Variante por rol y atajos |
| 3 | `caja_turno.jpeg` | Control de caja y turno | Parcial | Unificar apertura + corte, movimientos |
| 4 | `Inventarios.jpeg` | Inventario y catálogo | Parcial | KPIs, filtros, margen, estados |
| 5 | `Reportes.jpeg` | Reportes y analítica | Parcial | Gráficas interactivas y rango de fechas |
| 6 | `clientes y cuentas por cobrar.jpeg` | Clientes y fiado | **No existe** | Modelo completo de cliente y crédito |
| 7 | `proveedores.jpeg` | Proveedores y surtido | **No existe** | Modelo de proveedor y facturas |
| 8 | `Configuracion.jpeg` | Configuración del sistema | **No existe** | Configuración persistida |
| 9 | `login_fast.jpeg` | Login por selección rápida + PIN | **No existe** | PIN, terminal, turno, periféricos |
| 10 | `login_user.jpeg` | Login por correo o usuario | Parcial | Layout, terminal, recordar usuario |

## 3. Sistema de diseño

Todos los mockups comparten el mismo lenguaje visual. Se propone formalizarlo
como tokens CSS en un solo archivo, para que ninguna pantalla vuelva a llevar
estilos inline.

### 3.1 Color

| Token | Valor | Uso |
|---|---|---|
| `--bg-page` | `#F8FAFC` | Fondo de la aplicación |
| `--bg-card` | `#FFFFFF` | Tarjetas y tablas |
| `--bg-sidebar` | `#0B1220` | Barra lateral |
| `--bg-sidebar-hover` | `#151E2E` | Hover de ítem |
| `--border` | `#E2E8F0` | Bordes de 1px |
| `--text-primary` | `#0F172A` | Títulos y cifras |
| `--text-secondary` | `#64748B` | Etiquetas y subtítulos |
| `--text-muted` | `#94A3B8` | Metadatos |
| `--accent` | `#10B981` | CTA, ítem activo, éxito |
| `--accent-strong` | `#059669` | Hover y texto sobre claro |
| `--danger` | `#DC2626` | Salidas, faltantes, agotado |
| `--warning` | `#B45309` | Stock bajo, por pagar |
| `--info` | `#1D4ED8` | Información y enlaces |

El verde esmeralda es el color de acción en todas las pantallas: botón de
cobro, corte de turno, nuevo producto, nuevo cliente. No se usa para decorar.

### 3.2 Tipografía

- Familia: `Inter`, con `system-ui` como respaldo.
- Cifras monetarias: `font-variant-numeric: tabular-nums` para que las columnas
  de dinero alineen.
- Escala: KPI 28–32 px semibold, título de sección 20–24 px semibold, cuerpo
  14 px, etiqueta 12 px mayúsculas con `letter-spacing: 0.04em`.

### 3.3 Espaciado, radios y sombras

- Base de 4 px. Padding de tarjeta 20–24 px. Separación entre tarjetas 16–24 px.
- Radios: 8 px en inputs y botones, 12 px en tarjetas, 999 px en píldoras.
- Sombra única: `0 1px 2px rgba(15,23,42,.04), 0 1px 3px rgba(15,23,42,.06)`.
  Sin sombras profundas; la jerarquía la da el borde y el espacio.

### 3.4 Componentes a construir una sola vez

| Componente | Descripción | Aparece en |
|---|---|---|
| `kpi-card` | Etiqueta, cifra grande, subtexto, tendencia opcional | 3, 4, 5, 6, 7 |
| `badge` | Píldora con variantes éxito/aviso/peligro/info | 3, 4, 6, 7 |
| `chip` | Filtro seleccionable con emoji o icono | 1, 2, 4, 5 |
| `data-table` | Encabezado mayúsculas, hover de fila, acciones de icono | 3, 4, 6, 7 |
| `money` | Cifra alineada a la derecha con sufijo MXN atenuado | 1, 3, 4, 5, 6, 7 |
| `btn-primary` | Verde, con atajo de teclado a la derecha | 1, 2, 3, 4, 6, 7 |
| `panel` | Tarjeta con título y acciones en la cabecera | 1, 3, 5, 8 |
| `field` | Etiqueta, control y texto de ayuda | 8 |
| `toggle` | Interruptor para opciones booleanas | 8 |
| `alert-banner` | Franja inferior con mensaje y CTA | 4, 6 |
| `subnav` | Navegación vertical secundaria | 8 |

### 3.5 Barra lateral

Común a las ocho pantallas: fondo `--bg-sidebar`, marca arriba con marca
gráfica verde, ítems con icono de línea, ítem activo con borde izquierdo verde
de 3 px y fondo tenue, y tarjeta de usuario al pie con avatar, nombre, rol y
botón de cerrar sesión.

Ítems del mockup: Ventas, Inventario/SKU, Proveedores, Clientes, Caja/Turno,
Reportes, Configuración. Hoy el sidebar tiene Dashboard, Empleados,
Proveedores, Reporte y Corte. La propuesta reordena y renombra.

### 3.6 Atajos de teclado

Los mockups usan atajos en casi todos los botones. **Advertencia importante:**
en un navegador, `F5` recarga, `F11` pone pantalla completa y `F12` abre las
herramientas de desarrollo. No se pueden capturar de forma fiable sin
`preventDefault`, y en algunos navegadores ni así.

| Atajo del mockup | Acción | Viabilidad en navegador |
|---|---|---|
| `F2` | Enfocar buscador | Sí |
| `F4` | Abrir cajón / consultar precio | Sí |
| `F5` | Granel / gramos | **Conflictivo** (recarga) |
| `F6` | Cliente / registrar abono | Sí |
| `F7` | Buscar ticket | Sí |
| `F8` | Suspender cuenta | Sí |
| `F9` | Cancelar producto | Sí |
| `F10` | Cobrar e imprimir | **Conflictivo** (menú del navegador) |
| `F11` | Supervisor | **Conflictivo** (pantalla completa) |
| `F12` | Corte de turno | **Conflictivo** (devtools) |

Propuesta: conservar `F2`, `F4`, `F6`, `F7`, `F8`, `F9` y remapear los cuatro
conflictivos a combinaciones con `Alt` (`Alt+G` granel, `Alt+C` cobrar,
`Alt+S` supervisor, `Alt+T` corte), mostrando el atajo real en el botón. Si en
el futuro se empaqueta como app de escritorio, se recuperan las teclas F.

## 4. Brecha por pantalla

### 4.1 Ventas (`POS.jpeg`, `Pos - Cajero.jpeg`)

**Hoy:** `ventas_nueva.html` con buscador, modal de granel, formulario de pago
y botón de calcular. Funciona y está cubierto por tests.

**Falta respecto al mockup:** layout de tres columnas con panel de ticket fijo
a la derecha; folio visible; selector de cliente; descuento global; chips de
categoría con emoji; tarjetas de producto con imagen, precio por pieza y por
100 g, y stock; badges de Pieza/Granel por línea; botones de monto rápido
($260, $300, $500, Exacto); indicador de conexión y de turno; botones de
suspender y cancelar; atajos de teclado.

**Dependencia:** el campo de imagen de producto no existe en el modelo.

### 4.2 Caja y turno (`caja_turno.jpeg`)

**Hoy:** dos pantallas separadas, `apertura_caja.html` y `corte_caja.html`. El
corte calcula efectivo esperado y diferencia, pero no hay historial de
movimientos ni entradas y salidas de efectivo distintas de las ventas.

**Falta:** pantalla única con cuatro KPIs (fondo inicial, ventas del turno,
entradas/salidas, efectivo estimado); tabla de movimientos con tipo
(Fondo, Entrada, Salida, Venta), monto con signo y color, usuario y acciones;
panel de arqueo con totales por método, efectivo teórico, efectivo contado,
diferencia y desglose de monedas y billetes; botones de pre-corte y Reporte X.

**Dependencia:** hace falta un modelo de movimiento de caja con tipo, concepto
y referencia. Hoy `Movimientos` solo registra pagos de venta.

### 4.3 Inventario (`Inventarios.jpeg`)

**Hoy:** `inventarios/productos.html` con tabla y modales de alta por pieza y
por granel.

**Falta:** cuatro KPIs (total de productos, valor de inventario, stock crítico,
merma); barra de filtros combinables (texto, categoría, tipo, estado);
columnas de costo, margen calculado y estado con badge; paginación; exportar e
importar; imprimir etiquetas; banner inferior con sugerencia de pedido a
proveedores.

**Dependencia:** el margen se puede calcular con los campos actuales; el valor
de inventario también. La merma requiere un modelo nuevo.

### 4.4 Reportes (`Reportes.jpeg`)

**Hoy:** `reportes.html` con gráficas generadas en el servidor con matplotlib y
embebidas como PNG en base64.

**Falta:** selector de rango (Hoy, Ayer, Últimos 7 días, Este mes,
Personalizado); KPIs con tendencia contra el periodo anterior; gráfica de área
interactiva; dona de métodos de pago; top 5 de productos; barras horizontales
de ganancia por categoría; exportar a PDF y Excel.

**Cambio técnico:** reemplazar matplotlib por Chart.js. Elimina una dependencia
pesada del servidor, quita el coste de renderizar PNG en cada request y hace
las gráficas interactivas. `matplotlib`, `numpy` y `contourpy` salen de
`requirements.txt`.

### 4.5 Clientes (`clientes y cuentas por cobrar.jpeg`)

**Hoy:** no existe. Solo queda `clienteAdmin` en `ventas/admin.py:19`, sin
modelo y sin registrar.

**Falta:** modelo de cliente con datos de contacto, límite de crédito, saldo,
puntos y estado; modelo de abono; pantalla con KPIs, filtros, tabla con
historial de compras y estado de cuenta; registro de abono; impresión de estado
de cuenta.

**Dependencia:** es la misma entidad que necesita el CRM del `ADR-001`. Conviene
construirla una sola vez y que sirva a ambos objetivos.

### 4.6 Proveedores (`proveedores.jpeg`)

**Hoy:** `proveedores.html` no gestiona proveedores: administra marcas,
categorías y subcategorías. No hay entidad de proveedor.

**Falta:** modelo de proveedor con contacto, categoría principal, día de visita
y saldo; modelo de entrada de mercancía o factura; pantalla con KPIs, filtros,
tabla de proveedores con estado de pago, y listado de últimas entradas.

**Dependencia:** la entrada de mercancía debe incrementar stock de forma
atómica, igual que `handle_sale` lo descuenta.

### 4.7 Configuración (`Configuracion.jpeg`)

**Hoy:** no existe. Los valores viven hardcodeados en `settings.py`, como
`PORT_CASH_REGISTER = "/dev/ttyS7"`.

**Falta:** modelo de configuración persistida y pantalla con subnavegación:
datos de la tienda, ticket e impresora, báscula y gramos, usuarios y cajeros,
impuestos y moneda, respaldos, periféricos.

**Dependencia:** resuelve el pendiente del `PORT_CASH_REGISTER` configurable que
quedó abierto en el handoff.

### 4.8 Login (`login_fast.jpeg`, `login_user.jpeg`)

**Hoy:** `autorizacion/login.html`, 83 líneas. Un formulario de usuario y
contraseña sobre fondo plano, con logo y botón "Log In". `user_login`
(`ventas/views.py:513`) solo llama a `authenticate()` y redirige al dashboard.

**Falta respecto a los mockups:**

- Fondo fotográfico de tienda con tarjeta central blanca y sombra suave.
- Cabecera con selector de idioma, fecha y hora en vivo.
- Badge de contexto: *Caja 01 · Turno Activo: Mañana*.
- Dos pestañas: **Selección Rápida** y **Correo / Usuario**.
- Selección rápida: tarjetas con avatar, nombre, rol y turno, y estado
  (*Caja 01 asignada* / *Fuera de turno*).
- PIN de 4 dígitos con teclado numérico en pantalla (1–9, Borrar, 0, Aceptar).
- Selector de **Caja / Terminal** con los periféricos descritos.
- Botón *INGRESAR Y ABRIR CAJA* con atajo `Enter`.
- Enlaces *¿Olvidaste tu PIN? Solicitar al gerente* y *Cambiar de cajero*.
- Barra inferior de estado: báscula, impresora y lector.
- Pie con versión, soporte y estado del sistema.
- En la pestaña de usuario: *Recordar usuario en esta terminal* y
  *¿Olvidaste tu contraseña?*.

**Dependencias de modelo:** no existe PIN en `CustomUser`, no existe entidad de
**terminal** (hoy `Caja` es una sesión de caja, no un puesto físico), no existe
**turno** (Mañana/Tarde/Noche) y no hay registro de estado de periféricos.

**Nota de seguridad:** un PIN de 4 dígitos son 10,000 combinaciones. Sin
límite de intentos ni bloqueo por usuario, es fuerza bruta trivial en una red
local. La implementación debe incluir bloqueo tras N fallos, registro de
intentos y PIN almacenado con hash, nunca en claro.

## 5. Brecha de modelo de datos
| Entidad | Existe | Necesaria para |
|---|---|---|
| `cliente` | No | Clientes, fiado, CRM |
| `abono` | No | Cuentas por cobrar |
| `proveedor` | No | Proveedores y surtido |
| `entrada_mercancia` | No | Proveedores, stock |
| `movimiento_caja` | Parcial (`Movimientos` solo ventas) | Caja y turno |
| `configuracion` | No | Configuración |
| `merma` | No | Inventario |
| `Producto.imagen` | No | Ventas, inventario |
| `CustomUser.pin` | No | Login rápido |
| `terminal` | No | Login, caja, periféricos |
| `turno` | No | Login, caja, reportes |
| `intento_login` | No | Bloqueo por PIN |

## 6. Framework CSS: Bootstrap vs Tailwind

### 6.1 Medición del uso actual

| Métrica | Valor |
|---|---|
| Clases de Bootstrap en plantillas | **689** en 17 archivos |
| Atributos `data-bs-*` (componentes JS) | **61** |
| Modales con `data-bs-dismiss` | 27 |
| Modales con `data-bs-toggle` | 11 |
| Tooltips | 1 |
| Peso de `adminlte.min.css` | 1.4 MB |
| Peso de `bootstrap.min.css` | 156 KB |
| Peso de `b4.css` (Bootstrap 4 duplicado) | 140 KB |
| Bundler o build de CSS | **No existe** |

Plantillas con más carga de Bootstrap: `productos.html` (158), `ventas_nueva.html`
(123), `proveedores.html` (87), `empleados.html` (74), `dashboard.html` (52).

Dos hallazgos que condicionan la decisión:

1. **Ya hay Tailwind en el proyecto.** `caja/cash_register.html:7` carga
   `https://cdn.tailwindcss.com` y usa clases utilitarias (`min-h-screen`,
   `max-w-md`, `bg-black`). Es la única plantilla así: una isla de Tailwind por
   CDN dentro de un proyecto Bootstrap. Es deuda, no una base.
2. **No hay pipeline de build.** `package.json` solo declara `sweetalert2` y
   `toastify-js`; no hay bundler, PostCSS ni paso de compilación. Todo el CSS se
   sirve como archivo estático ya compilado.

### 6.2 Comparativa

| Criterio | Bootstrap 5 (actual) | Tailwind 3/4 |
|---|---|---|
| Coste de migración | 0 | **689 clases reescritas** en 17 plantillas |
| Componentes JS (modales, tooltips) | Incluidos, 61 usos ya funcionando | **No incluye**; requiere Headless UI, Alpine o JS propio |
| Paso de build | Ninguno | **Obligatorio**: Node + PostCSS + watcher en Docker |
| Peso en producción | 156 KB sin purgar | 10–30 KB purgado |
| Curva de aprendizaje | Media, clases semánticas | Alta, hay que memorizar utilidades |
| Velocidad de iteración visual | Media: pelear con estilos del framework | Alta: se compone en el HTML |
| Sistema de diseño propio | Se superpone con `!important` | Natural: los tokens son la base |
| Mantenimiento a largo plazo | Clases semánticas, fácil de leer | HTML denso, difícil de leer sin costumbre |
| Integración con Django templates | Directa | Directa, pero el purgado debe escanear `.html` |
| Riesgo de romper lo que funciona | Nulo | Alto en las 5 plantillas más cargadas |

### 6.3 Opciones evaluadas

**Opción A — Mantener Bootstrap 5 y añadir tokens (recomendada).**
Se conserva Bootstrap como base y se superpone el sistema de diseño de la
sección 3 con variables CSS y clases propias (`.kpi-card`, `.data-table`,
`.badge`). Los 61 componentes JS siguen funcionando sin tocar una línea.
Coste: 0 días de migración; el esfuerzo se concentra en la fase 0.

**Opción B — Migrar todo a Tailwind.**
Reescribir 689 clases, sustituir los 61 `data-bs-*` por componentes propios o
Alpine, montar Node + PostCSS en el `Dockerfile` y añadir un watcher al compose.
Coste estimado: 8–12 días solo de migración, más el riesgo de regresión visual
en las cinco plantillas más cargadas. No aporta nada que la opción A no logre.

**Opción C — Híbrido: Bootstrap para JS, Tailwind para lo nuevo.**
Mantener Bootstrap por sus modales y usar Tailwind solo en pantallas nuevas.
Es lo que ya pasa de facto con `cash_register.html`, y es la peor opción: dos
sistemas de utilidades conviviendo, dos formas de hacer lo mismo y ningún
criterio claro de cuál usar. Se rechaza.

### 6.4 Decisión

> **Superada el 2026-12-31.** El usuario decidió migrar a Tailwind con el
> sistema en una máquina offline. La ruta vigente está en
> `PLAN-001-tailwind-offline.md`. Se conserva el análisis siguiente como
> registro de la evaluación original.

Se adopta la **opción A**. Bootstrap 5 se queda; el sistema de diseño se
implementa con tokens CSS y componentes propios encima.

Motivos:

1. Los 61 componentes JS ya funcionan y reimplementarlos no aporta valor al
   usuario de mostrador.
2. No hay pipeline de build y montarlo solo para CSS añade complejidad
   operativa al despliegue en tienda.
3. El objetivo visual de los mockups se alcanza con tokens y CSS propio; no
   requiere utilidades atómicas.
4. La migración consume 8–12 días que rinden más en las fases 1 a 7.

### 6.5 Condiciones para revisar la decisión

Se reabre esta decisión solo si ocurre alguna de estas:

- Se adopta un frontend Kotlin o una SPA que ya traiga su propio sistema de
  estilos, y el HTML de Django deja de ser la superficie principal.
- Se monta un pipeline de build por otra razón (bundling de JS, por ejemplo), y
  el coste marginal de Tailwind baja a casi cero.
- El equipo crece y la velocidad de iteración visual se vuelve el cuello de
  botella real.

### 6.6 Acción inmediata derivada

Independiente de la decisión, hay que resolver en la fase 0:

1. Eliminar `adminlte.min.css` (1.4 MB) al sustituir el layout.
2. Eliminar `b4.css` (140 KB), que es Bootstrap 4 duplicado sobre Bootstrap 5.
3. Quitar el CDN de Tailwind de `cash_register.html` y reescribir esa plantilla
   con el sistema de diseño, para no dejar dos sistemas conviviendo.

## 7. Brecha técnica

1. **Conflicto de CSS.** `base.html` carga AdminLTE 3 y Bootstrap 5.0.2 a la
   vez. Son dos sistemas de layout distintos compitiendo. Hay que elegir uno:
   se propone conservar Bootstrap 5 y sustituir AdminLTE por el layout propio
   del sistema de diseño.
2. **Archivos JS cargados como CSS.** `base.html:35` y `base.html:44` cargan
   `sweetalert2.all.min.js` y `bootstrap.bundle.min.js` con
   `<link rel="stylesheet">`. Es un error real: el navegador intenta parsear
   JavaScript como hoja de estilos.
3. **Estilos inline por plantilla.** `dashboard.html` usa
   `style="font-size: 2.2rem;"` en cada tarjeta. Se sustituyen por clases.
4. **Gráficas en el servidor.** matplotlib + numpy + contourpy para PNG en
   base64. Se reemplazan por Chart.js en el cliente.
5. **Sin campo de imagen en producto.** Los mockups muestran fotografía por
   producto. Requiere `ImageField`, almacenamiento y miniaturas.
6. **Sin tokens.** No hay variables CSS; cada plantilla decide sus colores.

## 8. Plan por fases

| Fase | Alcance | Días | Depende de |
|---|---|---|---|
| 0 | Tokens, layout base, componentes, arreglo de CSS y JS | 3–4 | — |
| 0.5 | Login: dos pestañas, PIN, terminal y turno | 4–5 | Fase 0 |
| 1 | Ventas: layout de 3 columnas y panel de ticket | 4–5 | Fase 0 |
| 2 | Caja y turno unificado + `movimiento_caja` | 3–4 | Fase 0 |
| 3 | Inventario: KPIs, filtros, estados, exportar | 3 | Fase 0 |
| 4 | Reportes con Chart.js y rango de fechas | 3 | Fase 0 |
| 5 | Clientes y cuentas por cobrar | 5–6 | Fase 0, modelo `cliente` |
| 6 | Proveedores y surtido | 5–6 | Fase 0, modelo `proveedor` |
| 7 | Configuración persistida | 4 | Fase 0 |

Total estimado: 34–40 días de desarrollo.

**Orden recomendado:** Fase 0 primero, porque todo depende de los tokens.
Después el login (fase 0.5), porque es la puerta de entrada y define terminal y
turno, que Caja y Reportes consumen. Luego Ventas, donde se juega el dinero.
Después Caja, Inventario y Reportes, que no requieren modelos nuevos. Clientes,
Proveedores y Configuración al final, porque cada una arrastra migraciones.

## 9. Criterios de aceptación

| Fase | Criterio verificable |
|---|---|
| 0 | Ninguna plantilla usa `style=` para color o tipografía; un solo sistema de layout |
| 0 | Consola del navegador sin errores de MIME por JS cargado como CSS |
| 0.5 | Un cajero entra con PIN de 4 dígitos y la caja se abre en un solo flujo |
| 0.5 | Tras 5 PIN incorrectos la cuenta se bloquea y queda registrado el intento |
| 0.5 | El login por correo conserva el comportamiento actual y sus tests |
| 1 | Una venta completa se cobra sin tocar el ratón, solo con atajos |
| 1 | El panel de ticket muestra folio, cliente y desglose de IVA |
| 2 | El corte cuadra a 0.00 con el desglose de billetes capturado |
| 3 | El margen por producto coincide con precio menos costo |
| 4 | Cambiar de rango actualiza KPIs y gráficas sin recargar |
| 5 | Un abono reduce el saldo del cliente y queda en su historial |
| 6 | Una entrada de mercancía incrementa stock de forma atómica |
| 7 | Cambiar el puerto del cajón surte efecto sin editar código |

Los 15 tests actuales de `ventas/tests.py` deben seguir en verde en cada fase.

## 10. Riesgos

| Riesgo | Impacto | Mitigación |
|---|---|---|
| Reemplazar AdminLTE rompe plantillas existentes | Alto | Fase 0 con las 17 plantillas inventariadas y revisadas una por una |
| Atajos `F5`, `F10`, `F11`, `F12` no capturables | Medio | Remapear a `Alt+` y mostrar el atajo real en el botón |
| Clientes y Proveedores requieren migraciones | Medio | Hacerlas al final, con respaldo previo de la base |
| Alcance de 8 pantallas en una sola tanda | Alto | Fases cerradas y verificables, no una reescritura |
| Imágenes de producto sin almacenamiento definido | Bajo | Definir volumen o servicio de archivos antes de la fase 1 |
| PIN de 4 dígitos sin límite de intentos | **Alto** | Bloqueo tras 5 fallos, hash del PIN y registro de intentos en la fase 0.5 |
| Terminal y turno son entidades nuevas que Caja y Reportes consumen | Medio | Modelarlas en la fase 0.5 y migrar `Caja` para referenciarlas |
| Dos sistemas CSS conviviendo (Tailwind por CDN en `cash_register.html`) | Medio | Reescribir esa plantilla en la fase 0 con el sistema de diseño |

## 11. Referencias

- `docs/pos/` — los ocho mockups.
- `ventas/templates/base.html` — layout y carga de CSS/JS.
- `ventas/templates/ventas/ventas_nueva.html` — pantalla de venta actual.
- `ventas/templates/dashboard/reportes.html` — gráficas con matplotlib.
- `ventas/utils.py` — generación de PNG en base64.
- `ventas/admin.py:19` — `clienteAdmin` sin modelo.
- `ventas/templates/autorizacion/login.html` — login actual, 83 líneas.
- `ventas/views.py:513` — `user_login`, solo usuario y contraseña.
- `ventas/templates/caja/cash_register.html:7` — Tailwind por CDN, única isla.
- `ventas/static/lib/adminlite/css/adminlte.min.css` — 1.4 MB a retirar.
- `ventas/static/index/css/b4.css` — Bootstrap 4 duplicado, 140 KB.
- `ADR-001-arquitectura-crm.md` — modelo de cliente compartido.
- `PLAN-001-tailwind-offline.md` — ruta de migración a Tailwind sin internet.
