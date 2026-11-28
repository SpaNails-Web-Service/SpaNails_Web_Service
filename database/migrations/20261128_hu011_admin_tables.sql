USE spanails_backend;

CREATE TABLE IF NOT EXISTS roles_administrador (
  id_rol INT NOT NULL,
  nombre VARCHAR(50) NOT NULL,
  PRIMARY KEY (id_rol),
  UNIQUE KEY uq_roles_administrador_nombre (nombre)
) ENGINE=InnoDB;

INSERT INTO roles_administrador (id_rol, nombre) VALUES
  (1, 'Gerente'),
  (2, 'Recepcionista')
ON DUPLICATE KEY UPDATE nombre = VALUES(nombre);

CREATE TABLE IF NOT EXISTS administradores (
  id_admin INT NOT NULL AUTO_INCREMENT,
  nombre VARCHAR(120) NOT NULL,
  email VARCHAR(254) NOT NULL,
  password_hash VARCHAR(255) NOT NULL,
  id_rol INT NOT NULL,
  activo BOOLEAN NOT NULL DEFAULT TRUE,
  PRIMARY KEY (id_admin),
  UNIQUE KEY uq_administradores_email (email),
  CONSTRAINT fk_administradores_rol FOREIGN KEY (id_rol)
    REFERENCES roles_administrador (id_rol) ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB;
