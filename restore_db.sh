#!/bin/bash

# Ожидание запуска контейнера PostgreSQL
sleep 10

# Восстановление базы данных из дампа
docker exec -i biobarefac-db-1 psql -U postgres -d bioba < /tmp/db.sql