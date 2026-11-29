#!/bin/bash

set -e
echo "Cargando datos de prueba en centro_medico..."
docker exec -i mysql_db mysql --default-character-set=utf8mb4 -u root -proot centro_medico < db/seed.sql
echo "¡Listo! Datos de prueba cargados correctamente."