-- Base privada de Sello Fidelidad (crear con --jurisdiction=eu para que los datos se queden en la Unión Europea)
CREATE TABLE IF NOT EXISTS solicitudes (id INTEGER PRIMARY KEY AUTOINCREMENT, fecha TEXT NOT NULL, datos TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS solicitudes_fecha ON solicitudes (fecha);
