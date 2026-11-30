USE spanails_backend;

SET @add_cliente_activo = IF(
  EXISTS (
    SELECT 1
    FROM information_schema.COLUMNS
    WHERE TABLE_SCHEMA = DATABASE()
      AND TABLE_NAME = 'clientes'
      AND COLUMN_NAME = 'activo'
  ),
  'SELECT 1',
  'ALTER TABLE clientes ADD COLUMN activo BOOLEAN NOT NULL DEFAULT TRUE'
);
PREPARE hu016_statement FROM @add_cliente_activo;
EXECUTE hu016_statement;
DEALLOCATE PREPARE hu016_statement;

SET @add_admin_activo = IF(
  EXISTS (
    SELECT 1
    FROM information_schema.COLUMNS
    WHERE TABLE_SCHEMA = DATABASE()
      AND TABLE_NAME = 'administradores'
      AND COLUMN_NAME = 'activo'
  ),
  'SELECT 1',
  'ALTER TABLE administradores ADD COLUMN activo BOOLEAN NOT NULL DEFAULT TRUE'
);
PREPARE hu016_statement FROM @add_admin_activo;
EXECUTE hu016_statement;
DEALLOCATE PREPARE hu016_statement;
