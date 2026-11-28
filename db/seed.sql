USE centro_medico;

-- 1. MÉDICOS
INSERT IGNORE INTO medicos (matricula, nombre, apellido, dni, fecha_nacimiento, email, telefono, activo, id_especialidades) VALUES
('MN-10201', 'Juan', 'Pérez', '28456123', '1980-05-14', 'jperez@clinica.com', '1145678901', 1, (SELECT id FROM especialidades WHERE nombre = 'Cardiologia' LIMIT 1)),
('MN-10202', 'Laura', 'Gómez', '31789456', '1985-09-22', 'lgomez@clinica.com', '1145678902', 1, (SELECT id FROM especialidades WHERE nombre = 'Cardiologia' LIMIT 1)),
('MN-10203', 'Martín', 'Rodríguez', '29123789', '1982-11-03', 'mrodriguez@clinica.com', '1145678903', 1, (SELECT id FROM especialidades WHERE nombre = 'Pediatria' LIMIT 1));

-- 2. PACIENTES
INSERT IGNORE INTO pacientes (dni, nombre, apellido, email, fecha_nacimiento, telefono) VALUES
('35111222', 'Carlos', 'López', 'carlos.lopez@mail.com', '1990-03-10', '1155551111'),
('38444555', 'María', 'Fernández', 'maria.f@mail.com', '1994-07-19', '1155552222'),
('40777888', 'Sofía', 'Martínez', 'sofia.m@mail.com', '1998-12-01', '1155553333');

-- 3. AGENDAS (Limpiamos agendas previas de estos 3 médicos de prueba para no duplicar franjas)
DELETE FROM agenda WHERE id_medico IN (SELECT id FROM medicos WHERE matricula IN ('MN-10201', 'MN-10202', 'MN-10203'));

INSERT INTO agenda (dia_semana, hora_inicio, hora_fin, duracion_turno, id_medico, id_consultorio)
SELECT d.dia, '08:00:00', '13:00:00', 60, m.id, c.id
FROM (SELECT 'Lunes' AS dia UNION SELECT 'Martes' UNION SELECT 'Miercoles' UNION SELECT 'Jueves' UNION SELECT 'Viernes' UNION SELECT 'Sabado') d
JOIN medicos m ON m.matricula = 'MN-10201'
JOIN consultorios c ON c.numero = '1';

INSERT INTO agenda (dia_semana, hora_inicio, hora_fin, duracion_turno, id_medico, id_consultorio)
SELECT d.dia, '14:00:00', '19:00:00', 60, m.id, c.id
FROM (SELECT 'Lunes' AS dia UNION SELECT 'Martes' UNION SELECT 'Miercoles' UNION SELECT 'Jueves' UNION SELECT 'Viernes' UNION SELECT 'Sabado') d
JOIN medicos m ON m.matricula = 'MN-10202'
JOIN consultorios c ON c.numero = '1';

INSERT INTO agenda (dia_semana, hora_inicio, hora_fin, duracion_turno, id_medico, id_consultorio)
SELECT d.dia, '09:00:00', '14:00:00', 60, m.id, c.id
FROM (SELECT 'Lunes' AS dia UNION SELECT 'Martes' UNION SELECT 'Miercoles' UNION SELECT 'Jueves' UNION SELECT 'Viernes' UNION SELECT 'Sabado') d
JOIN medicos m ON m.matricula = 'MN-10203'
JOIN consultorios c ON c.numero = '2';

-- 4. TURNOS PARA HOY (Limpiamos turnos de hoy de estos médicos antes de reinsertarlos)
DELETE FROM turnos WHERE DATE(fecha_hora) = CURDATE() AND id_medico IN (SELECT id FROM medicos WHERE matricula IN ('MN-10201', 'MN-10202', 'MN-10203'));

INSERT INTO turnos (fecha_hora, estado, modalidad_pago, importe, id_paciente, id_medico, id_consultorio, id_cobertura)
SELECT CONCAT(CURDATE(), ' 08:00:00'), 'atendido', 'cobertura', 0.00, p.id, m.id, c.id, cob.id
FROM pacientes p, medicos m, consultorios c, coberturas cob
WHERE p.dni = '35111222' AND m.matricula = 'MN-10201' AND c.numero = '1' AND cob.nombre = 'OSDE';

INSERT INTO turnos (fecha_hora, estado, modalidad_pago, importe, id_paciente, id_medico, id_consultorio, id_cobertura)
SELECT CONCAT(CURDATE(), ' 09:00:00'), 'ausente', 'cobertura', 0.00, p.id, m.id, c.id, cob.id
FROM pacientes p, medicos m, consultorios c, coberturas cob
WHERE p.dni = '38444555' AND m.matricula = 'MN-10201' AND c.numero = '1' AND cob.nombre = 'OSDE';

INSERT INTO turnos (fecha_hora, estado, modalidad_pago, importe, id_paciente, id_medico, id_consultorio, id_cobertura)
SELECT CONCAT(CURDATE(), ' 10:00:00'), 'confirmado', 'particular', 15000.00, p.id, m.id, c.id, NULL
FROM pacientes p, medicos m, consultorios c
WHERE p.dni = '38444555' AND m.matricula = 'MN-10201' AND c.numero = '1';

INSERT INTO turnos (fecha_hora, estado, modalidad_pago, importe, id_paciente, id_medico, id_consultorio, id_cobertura)
SELECT CONCAT(CURDATE(), ' 11:00:00'), 'reservado', 'cobertura', 0.00, p.id, m.id, c.id, cob.id
FROM pacientes p, medicos m, consultorios c, coberturas cob
WHERE p.dni = '40777888' AND m.matricula = 'MN-10201' AND c.numero = '1' AND cob.nombre = 'OSDE';

INSERT INTO turnos (fecha_hora, estado, modalidad_pago, importe, id_paciente, id_medico, id_consultorio, id_cobertura)
SELECT CONCAT(CURDATE(), ' 14:00:00'), 'confirmado', 'cobertura', 0.00, p.id, m.id, c.id, cob.id
FROM pacientes p, medicos m, consultorios c, coberturas cob
WHERE p.dni = '35111222' AND m.matricula = 'MN-10202' AND c.numero = '1' AND cob.nombre = 'OSDE';

INSERT INTO turnos (fecha_hora, estado, modalidad_pago, importe, id_paciente, id_medico, id_consultorio, id_cobertura)
SELECT CONCAT(CURDATE(), ' 15:00:00'), 'cancelado', 'particular', 15000.00, p.id, m.id, c.id, NULL
FROM pacientes p, medicos m, consultorios c
WHERE p.dni = '38444555' AND m.matricula = 'MN-10202' AND c.numero = '1';

