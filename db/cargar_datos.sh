#!/bin/bash
set -e

if [ -f .env ]; then
    set -a
    source .env
    set +a
else
    echo "Error: No se encontró el archivo .env en la raíz del proyecto."
    exit 1
fi

if [ -z "$MYSQL_ROOT_PASSWORD" ] || [ -z "$DB_NAME" ]; then
    echo "Error: Faltan MYSQL_ROOT_PASSWORD o DB_NAME en el archivo .env."
    exit 1
fi

echo "Cargando datos de prueba en ${DB_NAME}..."
docker exec -i mysql_db mysql --default-character-set=utf8mb4 -u root -p"$MYSQL_ROOT_PASSWORD" "$DB_NAME" < db/seed.sql
echo "¡Listo! Datos de prueba cargados correctamente."
