USE centro_medico;

-- 1. Especialidades

INSERT INTO especialidades (id, nombre, descripcion) VALUES
(1, 'Clinica Medica', 'Atención general de adultos'),
(2, 'Cardiologia', 'Diagnóstico y tratamiento del corazón'),
(3, 'Pediatria', 'Atención de niños y adolescentes'),
(4, 'Ginecologia', 'Salud integral de la mujer'),
(5, 'Psicologia', 'Atención de la salud mental'),
(6, 'Traumatologia', 'Tratamiento de lesiones musculares y óseas'),
(7, 'Dermatologia', 'Enfermedades de la piel'),
(8, 'Oftalmologia', 'Atención de enfermedades de la vista');


-- 2. Coberturas

INSERT INTO coberturas (id, nombre, descripcion, activa, aceptada_por_clinica) VALUES
(1, 'OSDE', 'Cobertura medica OSDE', 1, 1),
(2, 'Galeno', 'Cobertura medica Galeno', 1, 1),
(3, 'Swiss Medical', 'Cobertura medica Swiss Medical', 1, 1),
(4, 'Medife', 'Cobertura medica Medife', 1, 1);


-- 3. Consultorios

INSERT INTO consultorios (id, numero, piso) VALUES
(1, '101', '1'),
(2, '201', '2'),
(3, '301', '3'),
(4, '401', '4');


-- 4. Médicos

INSERT INTO medicos (
    id, matricula, nombre, apellido, dni,
    fecha_nacimiento, email, telefono,
    activo, acepta_particular, id_especialidades
) VALUES
(1, 'MN-20001', 'Martin', 'Gomez', '30111001', '1980-04-12', 'martin.gomez@demo.com', '1123456701', 1, 1, 1),
(2, 'MN-20002', 'Lucia', 'Fernandez', '30111002', '1985-08-21', 'lucia.fernandez@demo.com', '1123456702', 1, 1, 1),
(3, 'MN-20003', 'Carlos', 'Perez', '30111003', '1978-02-15', 'carlos.perez@demo.com', '1123456703', 1, 1, 2),
(4, 'MN-20004', 'Mariana', 'Lopez', '30111004', '1982-11-09', 'mariana.lopez@demo.com', '1123456704', 1, 1, 2),
(5, 'MN-20005', 'Sofia', 'Martinez', '30111005', '1987-06-17', 'sofia.martinez@demo.com', '1123456705', 1, 1, 3),
(6, 'MN-20006', 'Diego', 'Rodriguez', '30111006', '1979-09-23', 'diego.rodriguez@demo.com', '1123456706', 1, 1, 3),
(7, 'MN-20007', 'Valentina', 'Sanchez', '30111007', '1984-03-14', 'valentina.sanchez@demo.com', '1123456707', 1, 1, 4),
(8, 'MN-20008', 'Andres', 'Romero', '30111008', '1981-12-05', 'andres.romero@demo.com', '1123456708', 1, 1, 4),
(9, 'MN-20009', 'Camila', 'Torres', '30111009', '1990-01-19', 'camila.torres@demo.com', '1123456709', 1, 1, 5),
(10, 'MN-20010', 'Pablo', 'Diaz', '30111010', '1983-07-28', 'pablo.diaz@demo.com', '1123456710', 1, 1, 5),
(11, 'MN-20011', 'Florencia', 'Alvarez', '30111011', '1986-05-11', 'florencia.alvarez@demo.com', '1123456711', 1, 1, 6),
(12, 'MN-20012', 'Javier', 'Ruiz', '30111012', '1977-10-30', 'javier.ruiz@demo.com', '1123456712', 1, 1, 6),
(13, 'MN-20013', 'Agustina', 'Benitez', '30111013', '1988-04-08', 'agustina.benitez@demo.com', '1123456713', 1, 1, 7),
(14, 'MN-20014', 'Nicolas', 'Herrera', '30111014', '1980-12-16', 'nicolas.herrera@demo.com', '1123456714', 1, 1, 7),
(15, 'MN-20015', 'Julieta', 'Castro', '30111015', '1989-02-25', 'julieta.castro@demo.com', '1123456715', 1, 1, 8),
(16, 'MN-20016', 'Federico', 'Morales', '30111016', '1976-06-03', 'federico.morales@demo.com', '1123456716', 1, 1, 8);


-- 5. Coberturas aceptadas por cada médico

INSERT INTO medico_cobertura (id_medico, id_cobertura) VALUES
(1, 1), (1, 2),
(2, 1), (2, 4),
(3, 1), (3, 3),
(4, 2), (4, 3),
(5, 1), (5, 4),
(6, 2), (6, 4),
(7, 1), (7, 3),
(8, 2), (8, 4),
(9, 1), (9, 3),
(10, 2), (10, 4),
(11, 1), (11, 2),
(12, 3), (12, 4),
(13, 1), (13, 3),
(14, 2), (14, 4),
(15, 1), (15, 2),
(16, 3), (16, 4);


-- 6. Agendas de los médicos
-- Cada médico trabaja de lunes a sábado.
-- Los horarios no se superponen dentro de cada consultorio.

INSERT INTO agenda (
    dia_semana, hora_inicio, hora_fin,
    duracion_turno, id_medico, id_consultorio
) VALUES

-- Consultorio 101
('Lunes', '08:00:00', '10:00:00', 30, 1, 1),
('Martes', '08:00:00', '10:00:00', 30, 1, 1),
('Miercoles', '08:00:00', '10:00:00', 30, 1, 1),
('Jueves', '08:00:00', '10:00:00', 30, 1, 1),
('Viernes', '08:00:00', '10:00:00', 30, 1, 1),
('Sabado', '08:00:00', '10:00:00', 30, 1, 1),

('Lunes', '10:00:00', '12:00:00', 30, 2, 1),
('Martes', '10:00:00', '12:00:00', 30, 2, 1),
('Miercoles', '10:00:00', '12:00:00', 30, 2, 1),
('Jueves', '10:00:00', '12:00:00', 30, 2, 1),
('Viernes', '10:00:00', '12:00:00', 30, 2, 1),
('Sabado', '10:00:00', '12:00:00', 30, 2, 1),

('Lunes', '13:00:00', '15:00:00', 30, 3, 1),
('Martes', '13:00:00', '15:00:00', 30, 3, 1),
('Miercoles', '13:00:00', '15:00:00', 30, 3, 1),
('Jueves', '13:00:00', '15:00:00', 30, 3, 1),
('Viernes', '13:00:00', '15:00:00', 30, 3, 1),
('Sabado', '13:00:00', '15:00:00', 30, 3, 1),

('Lunes', '15:00:00', '17:00:00', 30, 4, 1),
('Martes', '15:00:00', '17:00:00', 30, 4, 1),
('Miercoles', '15:00:00', '17:00:00', 30, 4, 1),
('Jueves', '15:00:00', '17:00:00', 30, 4, 1),
('Viernes', '15:00:00', '17:00:00', 30, 4, 1),
('Sabado', '15:00:00', '17:00:00', 30, 4, 1),

-- Consultorio 201
('Lunes', '08:00:00', '10:00:00', 30, 5, 2),
('Martes', '08:00:00', '10:00:00', 30, 5, 2),
('Miercoles', '08:00:00', '10:00:00', 30, 5, 2),
('Jueves', '08:00:00', '10:00:00', 30, 5, 2),
('Viernes', '08:00:00', '10:00:00', 30, 5, 2),
('Sabado', '08:00:00', '10:00:00', 30, 5, 2),

('Lunes', '10:00:00', '12:00:00', 30, 6, 2),
('Martes', '10:00:00', '12:00:00', 30, 6, 2),
('Miercoles', '10:00:00', '12:00:00', 30, 6, 2),
('Jueves', '10:00:00', '12:00:00', 30, 6, 2),
('Viernes', '10:00:00', '12:00:00', 30, 6, 2),
('Sabado', '10:00:00', '12:00:00', 30, 6, 2),

('Lunes', '13:00:00', '15:00:00', 30, 7, 2),
('Martes', '13:00:00', '15:00:00', 30, 7, 2),
('Miercoles', '13:00:00', '15:00:00', 30, 7, 2),
('Jueves', '13:00:00', '15:00:00', 30, 7, 2),
('Viernes', '13:00:00', '15:00:00', 30, 7, 2),
('Sabado', '13:00:00', '15:00:00', 30, 7, 2),

('Lunes', '15:00:00', '17:00:00', 30, 8, 2),
('Martes', '15:00:00', '17:00:00', 30, 8, 2),
('Miercoles', '15:00:00', '17:00:00', 30, 8, 2),
('Jueves', '15:00:00', '17:00:00', 30, 8, 2),
('Viernes', '15:00:00', '17:00:00', 30, 8, 2),
('Sabado', '15:00:00', '17:00:00', 30, 8, 2),

-- Consultorio 301
('Lunes', '08:00:00', '10:00:00', 30, 9, 3),
('Martes', '08:00:00', '10:00:00', 30, 9, 3),
('Miercoles', '08:00:00', '10:00:00', 30, 9, 3),
('Jueves', '08:00:00', '10:00:00', 30, 9, 3),
('Viernes', '08:00:00', '10:00:00', 30, 9, 3),
('Sabado', '08:00:00', '10:00:00', 30, 9, 3),

('Lunes', '10:00:00', '12:00:00', 30, 10, 3),
('Martes', '10:00:00', '12:00:00', 30, 10, 3),
('Miercoles', '10:00:00', '12:00:00', 30, 10, 3),
('Jueves', '10:00:00', '12:00:00', 30, 10, 3),
('Viernes', '10:00:00', '12:00:00', 30, 10, 3),
('Sabado', '10:00:00', '12:00:00', 30, 10, 3),

('Lunes', '13:00:00', '15:00:00', 30, 11, 3),
('Martes', '13:00:00', '15:00:00', 30, 11, 3),
('Miercoles', '13:00:00', '15:00:00', 30, 11, 3),
('Jueves', '13:00:00', '15:00:00', 30, 11, 3),
('Viernes', '13:00:00', '15:00:00', 30, 11, 3),
('Sabado', '13:00:00', '15:00:00', 30, 11, 3),

('Lunes', '15:00:00', '17:00:00', 30, 12, 3),
('Martes', '15:00:00', '17:00:00', 30, 12, 3),
('Miercoles', '15:00:00', '17:00:00', 30, 12, 3),
('Jueves', '15:00:00', '17:00:00', 30, 12, 3),
('Viernes', '15:00:00', '17:00:00', 30, 12, 3),
('Sabado', '15:00:00', '17:00:00', 30, 12, 3),

-- Consultorio 401
('Lunes', '08:00:00', '10:00:00', 30, 13, 4),
('Martes', '08:00:00', '10:00:00', 30, 13, 4),
('Miercoles', '08:00:00', '10:00:00', 30, 13, 4),
('Jueves', '08:00:00', '10:00:00', 30, 13, 4),
('Viernes', '08:00:00', '10:00:00', 30, 13, 4),
('Sabado', '08:00:00', '10:00:00', 30, 13, 4),

('Lunes', '10:00:00', '12:00:00', 30, 14, 4),
('Martes', '10:00:00', '12:00:00', 30, 14, 4),
('Miercoles', '10:00:00', '12:00:00', 30, 14, 4),
('Jueves', '10:00:00', '12:00:00', 30, 14, 4),
('Viernes', '10:00:00', '12:00:00', 30, 14, 4),
('Sabado', '10:00:00', '12:00:00', 30, 14, 4),

('Lunes', '13:00:00', '15:00:00', 30, 15, 4),
('Martes', '13:00:00', '15:00:00', 30, 15, 4),
('Miercoles', '13:00:00', '15:00:00', 30, 15, 4),
('Jueves', '13:00:00', '15:00:00', 30, 15, 4),
('Viernes', '13:00:00', '15:00:00', 30, 15, 4),
('Sabado', '13:00:00', '15:00:00', 30, 15, 4),

('Lunes', '15:00:00', '17:00:00', 30, 16, 4),
('Martes', '15:00:00', '17:00:00', 30, 16, 4),
('Miercoles', '15:00:00', '17:00:00', 30, 16, 4),
('Jueves', '15:00:00', '17:00:00', 30, 16, 4),
('Viernes', '15:00:00', '17:00:00', 30, 16, 4),
('Sabado', '15:00:00', '17:00:00', 30, 16, 4);


-- 7. Pacientes

INSERT INTO pacientes (
    id, dni, nombre, apellido, email, fecha_nacimiento, telefono
) VALUES
(1, '40111001', 'Ana', 'Garcia', 'ana.garcia@demo.com', '1995-03-12', '1140000001'),
(2, '40111002', 'Juan', 'Perez', 'juan.perez@demo.com', '1988-07-22', '1140000002'),
(3, '40111003', 'Carolina', 'Luna', 'carolina.luna@demo.com', '2000-01-15', '1140000003'),
(4, '40111004', 'Lucas', 'Mendez', 'lucas.mendez@demo.com', '1992-09-08', '1140000004'),
(5, '40111005', 'Paula', 'Suarez', 'paula.suarez@demo.com', '1985-11-19', '1140000005'),
(6, '40111006', 'Tomas', 'Acosta', 'tomas.acosta@demo.com', '1998-05-27', '1140000006'),
(7, '40111007', 'Micaela', 'Vega', 'micaela.vega@demo.com', '1993-12-02', '1140000007'),
(8, '40111008', 'Bruno', 'Silva', 'bruno.silva@demo.com', '1987-04-16', '1140000008'),
(9, '40111009', 'Rocio', 'Navarro', 'rocio.navarro@demo.com', '2001-06-10', '1140000009'),
(10, '40111010', 'Mateo', 'Ibarra', 'mateo.ibarra@demo.com', '1990-08-24', '1140000010'),
(11, '40111011', 'Candela', 'Rojas', 'candela.rojas@demo.com', '1996-02-18', '1140000011'),
(12, '40111012', 'Santiago', 'Cabrera', 'santiago.cabrera@demo.com', '1984-10-05', '1140000012');


-- 8. Turnos de prueba
-- Los turnos anteriores y futuros usan el mismo día de la semana
-- de ejecución del script. La agenda debe tener ese día habilitado.

INSERT INTO turnos (
    fecha_hora, estado, codigo_enviado_mail,
    horario_codigo_recepcionado, modalidad_pago,
    id_paciente, id_medico, id_consultorio, id_cobertura
) VALUES
(TIMESTAMP(DATE_SUB(CURDATE(), INTERVAL 7 DAY), '08:30:00'), 'atendido', 'DEMO-0001', NULL, 'particular', 1, 1, 1, NULL),
(TIMESTAMP(DATE_SUB(CURDATE(), INTERVAL 7 DAY), '10:30:00'), 'ausente', 'DEMO-0002', NULL, 'cobertura', 2, 2, 1, 1),
(TIMESTAMP(DATE_SUB(CURDATE(), INTERVAL 7 DAY), '13:30:00'), 'cancelado', 'DEMO-0003', NULL, 'cobertura', 3, 3, 1, 3),
(TIMESTAMP(DATE_SUB(CURDATE(), INTERVAL 7 DAY), '15:30:00'), 'confirmado', 'DEMO-0004', NULL, 'cobertura', 4, 4, 1, 2),
(TIMESTAMP(DATE_SUB(CURDATE(), INTERVAL 7 DAY), '08:30:00'), 'atendido', 'DEMO-0005', NULL, 'cobertura', 5, 5, 2, 1),
(TIMESTAMP(DATE_SUB(CURDATE(), INTERVAL 7 DAY), '10:30:00'), 'ausente', 'DEMO-0006', NULL, 'particular', 6, 6, 2, NULL),

(TIMESTAMP(DATE_ADD(CURDATE(), INTERVAL 7 DAY), '13:30:00'), 'reservado', 'DEMO-0007', NULL, 'cobertura', 7, 7, 2, 1),
(TIMESTAMP(DATE_ADD(CURDATE(), INTERVAL 7 DAY), '15:30:00'), 'reservado', 'DEMO-0008', NULL, 'cobertura', 8, 8, 2, 2),
(TIMESTAMP(DATE_ADD(CURDATE(), INTERVAL 7 DAY), '08:30:00'), 'reservado', 'DEMO-0009', NULL, 'cobertura', 9, 9, 3, 3),
(TIMESTAMP(DATE_ADD(CURDATE(), INTERVAL 7 DAY), '10:30:00'), 'reservado', 'DEMO-0010', NULL, 'particular', 10, 10, 3, NULL),
(TIMESTAMP(DATE_ADD(CURDATE(), INTERVAL 7 DAY), '13:30:00'), 'reservado', 'DEMO-0011', NULL, 'cobertura', 11, 11, 3, 1),
(TIMESTAMP(DATE_ADD(CURDATE(), INTERVAL 7 DAY), '15:30:00'), 'reservado', 'DEMO-0012', NULL, 'cobertura', 12, 12, 3, 3);