# Manual de usuario — SEPAN_POS_MARKET

**Versión:** 1.0 · **Fecha:** 2026-12-30
**Aplica a:** rama `develop`, commit `be74a40` en adelante.

Este manual describe el uso diario del punto de venta: abrir caja, cobrar,
cerrar el día y consultar reportes. Está escrito para el personal de tienda,
no para desarrolladores.

---

## 1. Entrar al sistema

1. Abre el navegador en la dirección que te dio el encargado, por ejemplo
   `http://192.168.249.189:8989/`.
2. Escribe tu **usuario** y **contraseña** y pulsa *Iniciar sesión*.
3. Si tus credenciales son correctas, el sistema te lleva a la pantalla que
   corresponde a tu rol.

> Si ves el mensaje *"No hay caja abierta para hoy"*, salta al apartado 2:
> no puedes vender hasta abrir la caja.

### Roles

| Rol | Qué puede hacer |
|---|---|
| **Empleado** | Abrir caja, vender, hacer corte. No entra al panel de administración. |
| **Manager** | Todo lo del empleado, más dashboard, informes, productos, proveedores y alta de usuarios. |
| **Administrador** | Igual que Manager, más acceso al panel de Django en `/sepan_pos_market_management/`. |

Si un Empleado intenta abrir una pantalla de administración, el sistema lo
regresa a la pantalla de venta.

---

## 2. Abrir la caja

Se hace **una sola vez al día**, al empezar el turno.

1. Entra a **Caja → Apertura** (`/ventas/caja/apertura/`).
2. Escribe el **monto inicial** en efectivo con el que arranca el cajón.
3. Pulsa *Aperturar*.

Verás el mensaje **"Caja abierta con éxito"**.

Errores frecuentes:

| Mensaje | Qué significa |
|---|---|
| *"Ya hay una caja abierta para hoy"* | Ya aperturaste hoy. No hace falta repetirlo. |
| *"El monto no puede estar vacío"* | Falta escribir la cantidad. |
| *"El monto debe ser un número decimal válido"* | Se escribió texto o un símbolo en lugar de un número. |

---

## 3. Cobrar una venta

Entra a **Ventas → Nueva venta** (`/ventas/nueva/`).

### 3.1 Buscar y agregar productos

- **Producto por pieza:** escribe el nombre o el código de barras en el
  buscador y selecciona el producto. Se agrega una pieza por clic; ajusta la
  cantidad si necesitas varias.
- **Producto a granel:** abre el modal de granel, captura los **gramos** o los
  **kilogramos** y confirma. El sistema calcula el importe con el precio por
  kilogramo.

El carrito muestra el total acumulado en **Cantidad total**.

> El sistema no te deja vender más de lo que hay en existencia. Si lo
> intentas, aparece *"No hay suficiente stock de \<producto\>"* y la venta no
> se guarda.

### 3.2 Cobrar

1. Pulsa *Calcular* para ver el total a pagar.
2. Captura cuánto entrega el cliente en uno o varios medios:
   **efectivo**, **tarjeta**, **transferencia**, **vales** u **otro**.
   Puedes combinarlos: por ejemplo, parte en efectivo y parte con tarjeta.
3. Confirma en el modal de confirmación.

Resultado correcto: **"Venta guardada exitosamente"** con el **cambio**
calculado.

Errores frecuentes:

| Mensaje | Qué significa |
|---|---|
| *"El pago es menor al total de la venta"* | Lo capturado no alcanza a cubrir el total. |
| *"No hay suficiente stock de \<producto\>"* | Alguien más vendió esas piezas o el inventario está mal capturado. |
| *"Ocurrió un error inesperado"* | El producto ya no existe o hubo un fallo del servidor. Anota qué producto era y avisa al encargado. |

> La venta es **todo o nada**: si algo falla a medio cobro, no se guarda
> nada, no se descuenta stock y no queda un pago suelto.

### 3.3 Abrir el cajón de dinero

El botón de cajón manda la señal al dispositivo conectado. Si la impresora o
el cajón no están conectados, el sistema responde con un aviso de error de
puerto serie; la venta **no** se ve afectada.

---

## 4. Cerrar el día (corte de caja)

1. Entra a **Caja → Corte** (`/ventas/caja/corte`).
2. Cuenta el efectivo físico del cajón y captura el **monto contado**.
3. Pulsa *Corte*.

El sistema calcula:

```
efectivo esperado = monto de apertura + entradas en efectivo − cambios entregados
diferencia        = efectivo contado − efectivo esperado
```

- **Diferencia 0.00** → el cajón cuadra.
- **Diferencia positiva** → sobra dinero.
- **Diferencia negativa** → falta dinero.

Al cerrar, la caja queda inactiva y los movimientos del día se marcan como
cortados, así que no vuelven a contar en el siguiente corte.

Si aparece *"No hay caja para el día"*, no aperturaste la caja: hazlo antes
de cortar.

---

## 5. Consultar ventas e informes

| Pantalla | Ruta | Qué muestra |
|---|---|---|
| Dashboard | `/dashboard/` | Resumen del día y accesos rápidos. |
| Ventas | `/dashboard/ventas/` | Listado de ventas con fecha, total y medio de pago. |
| Informes | `/dashboard/informes/` | Totales del día, la semana y el mes, con gráfica. |
| Detalle de venta | `/ventas/<folio>/` | Productos, cantidades y montos de una venta. |

En el detalle de una venta puedes imprimir el ticket.

> Los informes usan la zona horaria de la tienda (`America/Mexico_City`), así
> que el "día" empieza a medianoche local.

---

## 6. Administrar usuarios (Manager y Administrador)

Entra a **Dashboard → Usuarios** (`/dashboard/Usuarios/`).

- **Crear usuario:** botón de alta, captura usuario, correo, contraseña y
  **rol**. El correo no puede repetirse.
- **Eliminar usuario:** usa la acción de borrado del listado.

> Crear un usuario **no** cambia tu propia sesión: sigues siendo tú hasta que
> cierres sesión.

Solo un usuario con sesión iniciada y rol distinto de Empleado puede dar de
alta cuentas. La pantalla de registro ya no es pública.

---

## 7. Administrar productos

Entra a **Dashboard → Productos** (`/dashboard/productos/`).

- **Por pieza:** nombre, código de barras, categoría, subcategoría, marca,
  descripción, stock y precio.
- **A granel:** los mismos datos más el **precio por kilogramo**. El stock se
  lleva en gramos.

El código de barras es único: si lo repites, el sistema rechaza el alta.

Las categorías, subcategorías y marcas se administran desde el panel de
Django, en `/sepan_pos_market_management/`.

---

## 8. Preguntas frecuentes

**Cerré sesión sin hacer el corte, ¿se pierde la venta?**
No. Las ventas quedan guardadas. El corte lo puede hacer cualquier usuario
con caja abierta ese día.

**Corregí una venta y desapareció del reporte del día.**
Ya no ocurre: la fecha de la venta se fija al crearla y no cambia al
editarla.

**El sistema me saca a la pantalla de login todo el tiempo.**
Puede que el navegador esté bloqueando cookies. Revisa la configuración de
privacidad o usa otro navegador.

**Veo "DisallowedHost" al entrar por la red.**
La IP desde la que entras no está autorizada. Pide al encargado que la agregue
en `ALLOWED_HOSTS` del archivo `.env` y reinicie el servicio.

**¿Puedo vender sin abrir caja?**
No. El sistema te redirige a la apertura de caja.

---

## 9. A quién avisar

| Situación | A quién |
|---|---|
| Faltante o sobrante en el corte | Encargado de tienda |
| Producto con stock incorrecto | Encargado de tienda |
| Error del sistema o pantalla en blanco | Soporte técnico, con la hora exacta y lo que estabas haciendo |
