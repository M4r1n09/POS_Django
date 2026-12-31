# AGENTS.md — SEPAN_POS_MARKET (POS_Django)

Instrucciones para agentes que trabajen en este repositorio. El alcance de este
archivo es todo el árbol del proyecto.

## Git: el usuario hace los commits

**El agente no ejecuta `git commit`, `git push`, `git reset`, `git rebase` ni
ningún cambio de historia.** El usuario revisa el diff y hace el commit completo
él mismo.

Al cerrar un turno con cambios pendientes, el agente:

1. Deja los cambios en el árbol de trabajo, sin `git add`.
2. Muestra `git status --short` para que se vea qué quedó modificado.
3. Propone **un mensaje corto** de commit, listo para copiar.

Formato del mensaje propuesto:

- Una sola línea de asunto, en español, con el prefijo de tipo que ya usa el
  repo: `fix(ventas):`, `fix(seguridad):`, `fix(ui):`, `build(tailwind):`,
  `test(ventas):`, `docs:`, `docs[Handoff]:`.
- Máximo ~72 caracteres en el asunto.
- Sin cuerpo, sin listas de archivos, sin párrafos de justificación. El usuario
  escribe el resto si lo quiere.
- Entre 1 y 3 mensajes alternativos como máximo, nunca una lista larga.

Ejemplo de cierre válido:

```
 M HANDOFF.md
?? docs/pos/

Mensaje propuesto: docs[Handoff]: actualiza el estado al 2026-12-31
```

Lo que el agente **sí** puede hacer sin pedir permiso: `git status`, `git log`,
`git diff`, `git show`, `git branch -vv`, `git check-ignore`.

## Entorno

| Elemento | Valor |
|---|---|
| Stack | Django 5.2 + PostgreSQL 16 + Celery + Redis, Docker Compose v2 |
| Servicios | `web` (gunicorn, 8989→8000), `celery`, `redis` |
| Settings | `PuntoVenta.settings` |
| Python | 3.11 en la imagen |

```bash
docker compose up -d
docker compose restart web            # gunicorn NO recarga código
docker compose logs web --tail 30
docker compose exec web python manage.py <cmd>
```

`collectstatic` tarda ~40 s en cada arranque de `web`; el puerto responde después.

## Verificación obligatoria

Antes de declarar un cambio terminado:

```bash
docker compose exec -T web python manage.py test ventas
```

Los 15 tests de `ventas/tests.py` deben seguir en verde. Si el cambio toca
plantillas o CSS, además compilar y comprobar que el CSS se sirve:

```bash
./scripts/build-css.sh
curl -s -o /dev/null -w '%{http_code}\n' http://localhost:8989/static/css/tailwind.css
```

## Tailwind offline

El sistema final vive en una máquina **sin internet**. Reglas:

- Nunca usar el CDN de Tailwind en una plantilla.
- Nunca instalar Tailwind por npm ni requerir Node.
- El binario está en `tools/tailwind/tailwindcss` (ignorado por git) y, en el
  contenedor, en `/usr/local/bin/tailwindcss`.
- El CSS compilado `ventas/static/css/tailwind.css` **sí** se versiona.
- `assets/css/input.css` importa solo `theme` y `utilities`: **sin preflight**,
  porque su reset rompe Bootstrap mientras convivan.
- Tras editar plantillas o `input.css`: `./scripts/build-css.sh` y luego
  `docker compose restart web`.
- No pasar `--content` con rutas fuera del proyecto: impide que se emitan las
  utilidades de token. El script usa `--cwd` y el escaneo automático.

## Convenciones del código

- Comentarios y mensajes de UI en español; identificadores en inglés o español
  según el archivo existente, sin renombrar lo que ya funciona.
- No reformatear código que no se está cambiando.
- Las migraciones son código fuente y se versionan.
- `handle_sale` es atómico: cualquier operación nueva dentro de él hereda la
  transacción. No añadir llamadas de red síncronas ahí.

## Documentos del proyecto

| Archivo | Contenido |
|---|---|
| `HANDOFF.md` | Estado operativo y siguiente paso |
| `docs/MANUAL_USUARIO.md` | Flujo diario de tienda |
| `docs/ADR-001-arquitectura-crm.md` | Estrategia para integrar un CRM |
| `docs/DISENO-001-propuesta-visual.md` | Tokens, componentes y brecha por pantalla |
| `docs/PLAN-001-tailwind-offline.md` | Ruta de migración a Tailwind sin internet |
| `docs/pos/` | Mockups objetivo (sin trackear) |
