USE spanails_backend;

-- Valores iniciales para el cálculo de domicilio. La consulta evita duplicados
-- activos si la migración se ejecuta más de una vez.
INSERT INTO zonas (nombre_zona, estado, tarifa_domicilio)
SELECT 'Cabecera', 'Activo', 8000
WHERE NOT EXISTS (
  SELECT 1 FROM zonas
  WHERE LOWER(TRIM(nombre_zona)) = 'cabecera'
    AND LOWER(estado) = 'activo'
);

INSERT INTO zonas (nombre_zona, estado, tarifa_domicilio)
SELECT 'Provenza', 'Activo', 12000
WHERE NOT EXISTS (
  SELECT 1 FROM zonas
  WHERE LOWER(TRIM(nombre_zona)) = 'provenza'
    AND LOWER(estado) = 'activo'
);
