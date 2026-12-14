#!/bin/sh
set -eu
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" \
  -v app_password="$(cat /run/secrets/db_app)" <<'SQL'
CREATE ROLE cotiza LOGIN PASSWORD :'app_password';
CREATE TABLE cotizaciones (
 id BIGSERIAL PRIMARY KEY,
 cantidad INTEGER NOT NULL CHECK (cantidad BETWEEN 1 AND 100),
 precio NUMERIC NOT NULL CHECK (precio BETWEEN 0 AND 10000),
 total NUMERIC(14,2) NOT NULL,
 creado_en TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);
INSERT INTO cotizaciones(cantidad,precio,total) VALUES (2,10,20),(1,1.005,1.01),(3,0.1,0.3);
GRANT CONNECT ON DATABASE cotizasur TO cotiza;
GRANT USAGE ON SCHEMA public TO cotiza;
GRANT SELECT,INSERT ON cotizaciones TO cotiza;
GRANT USAGE,SELECT ON SEQUENCE cotizaciones_id_seq TO cotiza;
SQL
