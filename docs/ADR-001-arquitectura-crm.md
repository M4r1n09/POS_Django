# ADR-001 — Arquitectura para la integración de un CRM

- **Estado:** Propuesto
- **Fecha:** 2026-12-30
- **Contexto del repo:** `POS_Django` (SEPAN_POS_MARKET), rama `develop` en `2f4b269`
- **Decide:** equipo de desarrollo del POS
- **Reemplaza a:** ninguna decisión previa registrada

---

## 1. Contexto

SEPAN_POS_MARKET es un punto de venta para tienda con Django 5.2, PostgreSQL 16,
Celery + Redis y frontend en plantillas Django con Jazzmin. Está desplegado en
Docker Compose y su flujo de venta está verificado con 15 tests.

Tamaño actual del sistema:

| Métrica | Valor |
|---|---|
| Líneas de Python (sin migraciones) | 2,415 en 21 archivos |
| Líneas de plantillas HTML | 3,894 en 18 archivos |
| Vistas | 29 |
| Modelos | 12 |
| Endpoints que ya devuelven JSON | 28 |
| Tests | 15, todos en verde |

Se plantean tres objetivos futuros:

1. Integrar un CRM.
2. Migrar el backend de Django a FastAPI.
3. Reescribir el frontend en Kotlin.

## 2. Problema

El sistema no tiene forma de identificar a quién le vende. El modelo `Venta`
solo guarda `total`, `cambio`, `fecha_pedido`, `tipo_pago` y `subtotal`; no
existe un modelo `cliente` ni una clave foránea hacia él.

Hay evidencia de que esto se planeó y no se terminó: `ventas/admin.py:19`
define `clienteAdmin` con `list_display = ("id", "nombre", "apellido", "email",
"telefono")`, pero el modelo no existe y la clase nunca se registra en el admin.
Es código muerto.

Sin cliente identificado, un CRM no tiene entidad que sincronizar: solo podría
recibir totales de venta anónimos, lo que no aporta valor comercial.

Además, Celery y Redis corren en el compose **sin ninguna tarea registrada**
(`[tasks]` vacío). Hay infraestructura de asincronía pagada y sin usar.

## 3. Decisión

Se adopta una estrategia **incremental y desacoplada**, en cuatro etapas. No se
reescribe el sistema existente.

### Etapa 1 — Exponer una API sobre el Django actual

Instalar Django REST Framework y publicar endpoints versionados bajo `/api/v1/`.
Los 28 `JsonResponse` existentes se formalizan de forma gradual; no se eliminan
de golpe.

- Coste estimado: 1–2 días.
- Riesgo: bajo. No modifica el flujo de venta.
- Resultado: la API que el CRM y cualquier frontend futuro necesitan.

### Etapa 2 — Modelo de cliente y sincronización por outbox

1. Crear el modelo `cliente` (nombre, apellido, email, teléfono, `created_at`,
   `updated_at`) y registrarlo en el admin, reviviendo `clienteAdmin`.
2. Añadir `Venta.cliente` como FK opcional (`null=True, blank=True`) para no
   romper las ventas históricas ni obligar a capturar cliente en mostrador.
3. Registrar la primera tarea Celery que publique eventos a una cola:
   `venta_creada`, `cliente_creado`, `stock_bajo`.

**Regla dura:** el POS debe seguir vendiendo si el CRM está caído. Ninguna
llamada al CRM puede ser síncrona dentro de `handle_sale`. El evento se escribe
en la cola y se entrega después, con reintentos.

- Coste estimado: 3–5 días.
- Riesgo: medio, acotado por los tests existentes del flujo de venta.

### Etapa 3 — Frontend Kotlin, solo si se justifica

Se construye contra la API de la etapa 1, en paralelo y sin apagar el frontend
actual. Solo tiene sentido si la tienda migra a tablets Android con lector de
código de barras, impresora térmica y cajón por USB.

- Condición de entrada: la API de la etapa 1 debe estar estable y versionada.
- Riesgo: alto si se hace en paralelo con la etapa 2.

### Etapa 4 — FastAPI, solo como servicio adicional

Si en el futuro se necesita WebSocket para un dashboard en vivo o integraciones
async pesadas, se levanta un servicio FastAPI **al lado** de Django, no en su
lugar.

## 4. Alternativas consideradas

### 4.1 Migrar todo el backend a FastAPI (rechazada)

FastAPI aporta rendimiento y async. El cuello de botella real del POS no es
ninguno de los dos: es el puerto serie del cajón (`pyserial`, síncrono por
naturaleza) y una única base PostgreSQL en una sola tienda. No hay carga
concurrente que justifique async.

Lo que habría que reconstruir a mano:

| Django lo aporta | En FastAPI |
|---|---|
| Admin con Jazzmin para categorías, subcategorías, marcas y productos | No existe; se escribe a medida |
| Migraciones del ORM | Alembic, manual |
| Auth, sesiones, permisos, `user_is_not_employee` | A medida |
| Motor de plantillas y 18 templates | Se descartan completos |
| `transaction.atomic` en `handle_sale` | Transacciones manuales por sesión |

Reconstruir eso equivale a reescribir cerca del 60% de lo que ya funciona y
está probado, con resultado funcionalmente idéntico. Se rechaza.

### 4.2 Reescribir frontend y backend a la vez (rechazada)

Migrar las dos capas simultáneamente deja el sistema sin versión operativa
durante toda la transición. Se rechaza por riesgo operativo.

### 4.3 Integración síncrona con el CRM dentro de `handle_sale` (rechazada)

Si el CRM no responde, la venta falla o queda lenta. Viola la regla de
disponibilidad del POS. Se rechaza.

## 5. Consecuencias

### Positivas

- El CRM se integra sin reescribir el POS.
- La API versionada habilita cualquier frontend futuro, incluido Kotlin.
- Se aprovecha Celery + Redis, ya desplegados y hoy ociosos.
- El flujo de venta permanece cubierto por los 15 tests existentes.

### Negativas y riesgos

- Se mantiene Django, con su curva de aprendizaje para quien llegue nuevo.
- La sincronización por outbox exige idempotencia en el consumidor: un evento
  puede entregarse más de una vez.
- La FK opcional en `Venta` deja ventas sin cliente; los reportes del CRM
  deben tolerar ese nulo.
- Si la etapa 2 se retrasa, la etapa 3 queda bloqueada por falta de API estable.

### Métricas de éxito

| Etapa | Criterio |
|---|---|
| 1 | `/api/v1/ventas/` responde y está cubierto por tests |
| 2 | Una venta genera un evento entregado al CRM sin bloquear la respuesta |
| 2 | Con el CRM caído, la venta se guarda igual y el evento se reintenta |
| 3 | La app Kotlin completa una venta contra la misma API |

## 6. Plan inmediato (próxima semana)

1. Crear el modelo `cliente` y la FK opcional en `Venta`, con migración.
2. Revivir `clienteAdmin` registrándolo en el admin.
3. Instalar DRF y exponer `GET /api/v1/ventas/` y `POST /api/v1/ventas/`.
4. Registrar la primera tarea Celery que publique `venta_creada`.
5. Añadir tests de la API y del evento.

## 7. Referencias

- `HANDOFF.md` — estado operativo del proyecto.
- `docs/MANUAL_USUARIO.md` — flujo funcional verificado.
- `ventas/tests.py` — 15 tests del flujo de venta y regresiones B3–B5.
- `ventas/admin.py:19` — `clienteAdmin` sin modelo asociado.
- `PuntoVenta/celery.py` — Celery configurado, sin tareas registradas.
