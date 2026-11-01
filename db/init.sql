-- Tabla especialidades
CREATE DATABASE IF NOT EXISTS centro_medico;

USE centro_medico;

CREATE TABLE IF NOT EXISTS especialidades (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(50) NOT NULL,
    descripcion VARCHAR(255)
);

-- Tabla médicos
CREATE TABLE IF NOT EXISTS medicos (
    id INT AUTO_INCREMENT PRIMARY KEY,
    matricula VARCHAR(50) NOT NULL UNIQUE,
    nombre VARCHAR(50) NOT NULL,
    apellido VARCHAR(50) NOT NULL,
    activo TINYINT(1) NOT NULL DEFAULT 1,
    id_especialidades INT NOT NULL,

    FOREIGN KEY(id_especialidades)
        REFERENCES especialidades(id)
);

-- Tabla coberturas

CREATE TABLE IF NOT EXISTS coberturas (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL UNIQUE,
    descripcion VARCHAR(255),
    activa TINYINT(1) NOT NULL DEFAULT 1,
    aceptada_por_clinica TINYINT(1) NOT NULL DEFAULT 1
);

-- Tabla medico_cobertura

CREATE TABLE IF NOT EXISTS medico_cobertura (
    id_medico INT NOT NULL,
    id_cobertura INT NOT NULL,

    PRIMARY KEY (id_medico, id_cobertura),

    FOREIGN KEY (id_medico)
        REFERENCES medicos(id),

    FOREIGN KEY (id_cobertura)
        REFERENCES coberturas(id)
);