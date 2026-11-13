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


-- Tabla consultorios
CREATE TABLE IF NOT EXISTS consultorios (
    id INT AUTO_INCREMENT PRIMARY KEY,
    numero VARCHAR(20) NOT NULL,
    piso INT NOT NULL
);

-- Tabla agenda
CREATE TABLE IF NOT EXISTS agenda (
    id INT AUTO_INCREMENT PRIMARY KEY,
    dia_semana VARCHAR(15) NOT NULL,
    hora_inicio TIME NOT NULL,
    hora_fin TIME NOT NULL,
    duracion_turno INT NOT NULL,
    id_medico INT NOT NULL,
    id_consultorio INT NOT NULL,

    FOREIGN KEY (id_medico)
        REFERENCES medicos(id),

    FOREIGN KEY (id_consultorio)
        REFERENCES consultorios(id)
);


-- Tabla usuarios internos
CREATE TABLE IF NOT EXISTS usuarios (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(75) NOT NULL,
    apellido VARCHAR(75) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    rol ENUM('administrador', 'recepcionista') NOT NULL,
    activo TINYINT(1) NOT NULL DEFAULT 1,
    creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabla pacientes
CREATE TABLE IF NOT EXISTS pacientes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(75) NOT NULL,
    apellido VARCHAR(75) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    telefono VARCHAR(20),
    fecha_nacimiento DATE
);

-- Tabla turnos
CREATE TABLE IF NOT EXISTS turnos (
    id INT AUTO_INCREMENT PRIMARY KEY,
    fecha_hora DATETIME NOT NULL,
    estado ENUM(
        'disponible',
        'reservado',
        'confirmado',
        'atendido',
        'cancelado',
        'ausente'
    ) NOT NULL DEFAULT 'disponible',

    codigo_enviado_mail VARCHAR(255) UNIQUE,
    hora_escaneo DATETIME,
    modalidad_pago ENUM(
        'cobertura',
        'particular'
    ),
    importe DECIMAL(10,2),
    id_paciente INT,
    id_medico INT NOT NULL,
    id_consultorio INT NOT NULL,
    id_cobertura INT,

    FOREIGN KEY (id_paciente)
        REFERENCES pacientes(id),

    FOREIGN KEY (id_medico)
        REFERENCES medicos(id),

    FOREIGN KEY (id_consultorio)
        REFERENCES consultorios(id),

    FOREIGN KEY (id_cobertura)
        REFERENCES coberturas(id),

    UNIQUE (id_medico, fecha_hora),
    UNIQUE (id_consultorio, fecha_hora),

    CHECK (importe IS NULL OR importe >= 0),

    CHECK (
        (modalidad_pago IS NULL AND id_cobertura IS NULL)
        OR
        (modalidad_pago = 'cobertura' AND id_cobertura IS NOT NULL)
        OR
        (modalidad_pago = 'particular' AND id_cobertura IS NULL)
    )
);

-- DATOS ESPECIALIDADES
 
INSERT INTO especialidades (nombre, descripcion) VALUES
('Clinica Medica', 'Atencion primaria y diagnostico general de adultos'),
('Cardiologia', 'Diagnostico y tratamiento de enfermedades del corazon y sistema circulatorio'),
('Pediatria', 'Atencion medica integral de ninios y adolescentes'),
('Ginecologia', 'Salud del sistema reproductor femenino y atencion de la mujer'),
('Psicologia', 'Evaluacion, prevencion y tratamiento de la salud mental'),
('Traumatologia', 'Tratamiento de lesiones oseas, articulares y musculares'),
('Dermatologia', 'Cuidado, prevencion y tratamiento de afecciones de la piel'),
('Oftalmologia', 'Cuidado de la salud visual y enfermedades oculares');


