#!/bin/bash

# Ожидание запуска контейнера PostgreSQL
# sleep 10

# Восстановление базы данных из дампа
docker exec -i biobarefac-db-1 pg_restore -U postgres -d bioba -c -v < ./db.sql