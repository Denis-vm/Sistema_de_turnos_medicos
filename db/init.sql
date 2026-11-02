CREATE DATABASE IF NOT EXISTS centro_medico;

USE centro_medico;

-- ESPECIALIDADES
 
CREATE TABLE  IF NOT EXISTS especialidades (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(50) NOT NULL,
    descripcion VARCHAR(255)
);

-- COBERTURAS
 
CREATE TABLE IF NOT EXISTS coberturas (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    descripcion VARCHAR(255),
    activa TINYINT(1) DEFAULT 1,
    aceptada_por_clinica TINYINT(1) DEFAULT 1
);

-- MEDICOS
 
CREATE TABLE  IF NOT EXISTS medicos (
    id INT AUTO_INCREMENT PRIMARY KEY,
    matricula VARCHAR(50) NOT NULL UNIQUE,
    nombre VARCHAR(50) NOT NULL,
    apellido VARCHAR(50) NOT NULL,
    activo TINYINT(1) DEFAULT 1,
    id_especialidad INT,
    FOREIGN KEY (id_especialidad) REFERENCES especialidades(id)
);

-- MEDICO_COBERTURA
  
CREATE TABLE IF NOT EXISTS medico_cobertura (
    id_medico INT NOT NULL,
    id_cobertura INT NOT NULL,
    PRIMARY KEY (id_medico, id_cobertura),
    FOREIGN KEY (id_medico) REFERENCES medicos(id),
    FOREIGN KEY (id_cobertura) REFERENCES coberturas(id)
);

INSERT INTO especialidades (nombre, descripcion) VALUES
('Clinica Medica', 'Atencion primaria y diagnostico general de adultos'),
('Cardiologia', 'Diagnostico y tratamiento de enfermedades del corazon y sistema circulatorio'),
('Pediatria', 'Atención médica integral de niños y adolescentes'),
('Ginecologia', 'Salud del sistema reproductor femenino y atencion de la mujer'),
('Psicologia', 'Evaluacion, prevención y tratamiento de la salud mental'),
('Traumatologia', 'Tratamiento de lesiones oseas, articulares y musculares'),
('Dermatologia', 'Cuidado, prevencion y tratamiento de afecciones de la piel'),
('Oftalmologia', 'Cuidado de la salud visual y enfermedades oculares');