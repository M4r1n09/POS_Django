#!/bin/sh
# ============================================================
# entrypoint.sh - SEPAN_POS_MARKET
# Prepara el contenedor y luego ejecuta el comando recibido.
# ============================================================
set -e

export DJANGO_SETTINGS_MODULE="${DJANGO_SETTINGS_MODULE:-PuntoVenta.settings}"
export PYTHONPATH="/app:${PYTHONPATH}"

# Matplotlib intenta escribir en /.config; sin HOME escribible falla.
export MPLCONFIGDIR="${MPLCONFIGDIR:-/tmp/matplotlib}"
export HOME="${HOME:-/tmp}"

echo "=== Django Startup ==="
echo "DJANGO_SETTINGS_MODULE=$DJANGO_SETTINGS_MODULE"
echo "ALLOWED_HOSTS=$ALLOWED_HOSTS"

# NAME_PROJECT no viene del entorno: django-environ la lee del archivo
# .env. Se muestra el valor efectivo para que el log no enganie.
if [ -f /app/.env ]; then
    echo "NAME_PROJECT=$(grep -E '^[[:space:]]*NAME_PROJECT=' /app/.env | tail -1 | cut -d= -f2- | tr -d '\r')"
else
    echo "NAME_PROJECT=(sin /app/.env)"
fi

cd /app

# ------------------------------------------------------------
# 1) Espera de base de datos (solo si WAIT_FOR_DB=1)
#    Por defecto el proyecto usa SQLite, asi que esperar un
#    puerto TCP colgaria el arranque para siempre.
#    Activalo cuando migres a PostgreSQL:
#      WAIT_FOR_DB=1 DB_HOST=... DB_PORT=5432
# ------------------------------------------------------------
if [ "${WAIT_FOR_DB:-0}" = "1" ]; then
    echo "=== Esperando base de datos en ${DB_HOST:-127.0.0.1}:${DB_PORT:-5432} ==="
    python - <<'PY'
import os
import socket
import time

host = os.getenv('DB_HOST', '127.0.0.1')
port = int(os.getenv('DB_PORT', '5432'))
timeout = int(os.getenv('DB_WAIT_TIMEOUT', '60'))
deadline = time.time() + timeout

while True:
    try:
        with socket.create_connection((host, port), timeout=2):
            break
    except OSError:
        if time.time() > deadline:
            raise SystemExit(f"Base de datos no accesible en {host}:{port} tras {timeout}s")
        time.sleep(2)

print(f"Base de datos accesible en {host}:{port}")
PY
else
    echo "=== WAIT_FOR_DB!=1: se omite la espera de base de datos (SQLite) ==="
fi

# ------------------------------------------------------------
# 2) Migraciones
#    El worker de Celery no debe migrar: solo el servicio web.
#    RUN_MAKEMIGRATIONS=1 es opt-in porque generar migraciones en
#    runtime crea archivos con dueno root sobre el volumen montado.
# ------------------------------------------------------------
case "$1" in
    celery*)
        echo "=== Servicio Celery: se omiten migraciones ==="
        ;;
    *)
        if [ "${RUN_MAKEMIGRATIONS:-0}" = "1" ]; then
            echo "=== Running makemigrations ==="
            python manage.py makemigrations --noinput
        fi

        echo "=== Running migrations ==="
        python manage.py migrate --noinput

        # # Siembra inicial idempotente, antes de levantar el servidor.
        # if [ "${SEED_DATA:-0}" = "1" ]; then
        #     echo "=== Seed inicial (SEED_DATA=1) ==="
        #     python manage.py seed_data
        # fi
        ;;
esac

# ------------------------------------------------------------
# 3) Estaticos
#    gunicorn no sirve /static/; WhiteNoise los toma de STATIC_ROOT.
#    Por eso collectstatic corre por defecto en el servicio web.
#    STATIC_ROOT apunta fuera del volumen montado para no dejar
#    archivos con dueno root en el repo.
# ------------------------------------------------------------
case "$1" in
    celery*)
        ;;
    *)
        if [ "${COLLECT_STATIC:-1}" = "1" ]; then
            echo "=== collectstatic -> ${STATIC_ROOT:-/app/staticfiles} ==="
            python manage.py collectstatic --noinput --clear >/dev/null
            echo "archivos estaticos: $(find "${STATIC_ROOT:-/app/staticfiles}" -type f | wc -l)"
        fi
        ;;
esac

# ------------------------------------------------------------
# 4) Ejecucion
#    Sin argumentos arranca gunicorn; con argumentos ejecuta esos
#    (asi el servicio celery define su propio comando).
# ------------------------------------------------------------
if [ "$#" -eq 0 ]; then
    echo "=== Starting gunicorn on 0.0.0.0:${GUNICORN_PORT:-8000} ==="
    set -- gunicorn PuntoVenta.wsgi:application \
        --bind "0.0.0.0:${GUNICORN_PORT:-8000}" \
        --workers "${GUNICORN_WORKERS:-3}" \
        --access-logfile - \
        --error-logfile - \
        --log-level "${GUNICORN_LOG_LEVEL:-info}"
fi

exec "$@"
