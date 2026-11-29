SET NAMES utf8mb4;
USE centro_medico;

INSERT INTO consultorios (numero, piso)
SELECT * FROM (
    SELECT '1' AS numero, 'Planta baja' AS piso
    UNION ALL SELECT '2', 'Primer piso'
    UNION ALL SELECT '3', 'Primer piso'
    UNION ALL SELECT '4', 'Segundo piso'
) AS tmp
WHERE NOT EXISTS (SELECT 1 FROM consultorios LIMIT 1);

INSERT INTO medicos (matricula, nombre, apellido, dni, fecha_nacimiento, email, telefono, activo, id_especialidades) VALUES
('MN-10201', 'Juan', 'Pérez', '28456123', '1980-05-14', 'jperez@clinica.com', '1145678901', 1, (SELECT id FROM especialidades WHERE nombre = 'Cardiologia' LIMIT 1)),
('MN-10202', 'Laura', 'Gómez', '31789456', '1985-09-22', 'lgomez@clinica.com', '1145678902', 1, (SELECT id FROM especialidades WHERE nombre = 'Cardiologia' LIMIT 1)),
('MN-10203', 'Martín', 'Rodríguez', '29123789', '1982-11-03', 'mrodriguez@clinica.com', '1145678903', 1, (SELECT id FROM especialidades WHERE nombre = 'Pediatria' LIMIT 1)),
('MN-10204', 'Valeria', 'Sánchez', '33456789', '1987-04-18', 'vsanchez@clinica.com', '1145678904', 1, (SELECT id FROM especialidades WHERE nombre = 'Clinica Medica' LIMIT 1)),
('MN-10205', 'Diego', 'Fernández', '27987654', '1979-08-30', 'dfernandez@clinica.com', '1145678905', 1, (SELECT id FROM especialidades WHERE nombre = 'Dermatologia' LIMIT 1))
ON DUPLICATE KEY UPDATE nombre = VALUES(nombre), apellido = VALUES(apellido), activo = 1;

INSERT INTO pacientes (dni, nombre, apellido, email, fecha_nacimiento, telefono) VALUES
('35111222', 'Carlos', 'López', 'carlos.lopez@mail.com', '1990-03-10', '1155551111'),
('38444555', 'María', 'Fernández', 'maria.f@mail.com', '1994-07-19', '1155552222'),
('40777888', 'Sofía', 'Martínez', 'sofia.m@mail.com', '1998-12-01', '1155553333'),
('32999000', 'Lucas', 'Gutiérrez', 'lucas.g@mail.com', '1988-06-25', '1155554444'),
('42123456', 'Camila', 'Romero', 'camila.r@mail.com', '2001-01-15', '1155555555'),
('29888777', 'Jorge', 'Méndez', 'jorge.m@mail.com', '1983-10-08', '1155556666')
ON DUPLICATE KEY UPDATE nombre = VALUES(nombre), apellido = VALUES(apellido);

DELETE FROM agenda WHERE id_medico IN (
    SELECT id FROM medicos WHERE matricula IN ('MN-10201', 'MN-10202', 'MN-10203', 'MN-10204', 'MN-10205')
);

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

INSERT INTO agenda (dia_semana, hora_inicio, hora_fin, duracion_turno, id_medico, id_consultorio)
SELECT d.dia, '08:00:00', '12:00:00', 60, m.id, c.id
FROM (SELECT 'Lunes' AS dia UNION SELECT 'Martes' UNION SELECT 'Miercoles' UNION SELECT 'Jueves' UNION SELECT 'Viernes' UNION SELECT 'Sabado') d
JOIN medicos m ON m.matricula = 'MN-10204'
JOIN consultorios c ON c.numero = '3';

INSERT INTO agenda (dia_semana, hora_inicio, hora_fin, duracion_turno, id_medico, id_consultorio)
SELECT d.dia, '14:00:00', '19:00:00', 60, m.id, c.id
FROM (SELECT 'Lunes' AS dia UNION SELECT 'Martes' UNION SELECT 'Miercoles' UNION SELECT 'Jueves' UNION SELECT 'Viernes' UNION SELECT 'Sabado') d
JOIN medicos m ON m.matricula = 'MN-10205'
JOIN consultorios c ON c.numero = '4';

SET @dia_inicio = IF(WEEKDAY(CURDATE()) = 6, DATE_ADD(CURDATE(), INTERVAL 1 DAY), CURDATE());

DELETE FROM turnos
WHERE DATE(fecha_hora) BETWEEN @dia_inicio AND DATE_ADD(@dia_inicio, INTERVAL 5 DAY)
  AND id_medico IN (SELECT id FROM medicos WHERE matricula IN ('MN-10201', 'MN-10202', 'MN-10203', 'MN-10204', 'MN-10205'));

INSERT INTO turnos (fecha_hora, estado, modalidad_pago, importe, id_paciente, id_medico, id_consultorio, id_cobertura)
SELECT CONCAT(DATE_ADD(@dia_inicio, INTERVAL n.d DAY), ' 08:00:00'), 'atendido', 'cobertura', 0.00, p.id, m.id, c.id, cob.id
FROM (SELECT 0 AS d UNION SELECT 1 UNION SELECT 2 UNION SELECT 3 UNION SELECT 4 UNION SELECT 5) n
JOIN pacientes p ON p.dni = '35111222'
JOIN medicos m ON m.matricula = 'MN-10201'
JOIN consultorios c ON c.numero = '1'
JOIN coberturas cob ON cob.nombre = 'OSDE';

INSERT INTO turnos (fecha_hora, estado, modalidad_pago, importe, id_paciente, id_medico, id_consultorio, id_cobertura)
SELECT CONCAT(DATE_ADD(@dia_inicio, INTERVAL n.d DAY), ' 09:00:00'), IF(n.d % 2 = 0, 'ausente', 'atendido'), 'cobertura', 0.00, p.id, m.id, c.id, cob.id
FROM (SELECT 0 AS d UNION SELECT 1 UNION SELECT 2 UNION SELECT 3 UNION SELECT 4 UNION SELECT 5) n
JOIN pacientes p ON p.dni = '38444555'
JOIN medicos m ON m.matricula = 'MN-10201'
JOIN consultorios c ON c.numero = '1'
JOIN coberturas cob ON cob.nombre = 'Swiss Medical';

INSERT INTO turnos (fecha_hora, estado, modalidad_pago, importe, id_paciente, id_medico, id_consultorio, id_cobertura)
SELECT CONCAT(DATE_ADD(@dia_inicio, INTERVAL n.d DAY), ' 10:00:00'), 'confirmado', 'particular', 18000.00, p.id, m.id, c.id, NULL
FROM (SELECT 0 AS d UNION SELECT 1 UNION SELECT 2 UNION SELECT 3 UNION SELECT 4 UNION SELECT 5) n
JOIN pacientes p ON p.dni = '40777888'
JOIN medicos m ON m.matricula = 'MN-10201'
JOIN consultorios c ON c.numero = '1';

INSERT INTO turnos (fecha_hora, estado, modalidad_pago, importe, id_paciente, id_medico, id_consultorio, id_cobertura)
SELECT CONCAT(DATE_ADD(@dia_inicio, INTERVAL n.d DAY), ' 12:00:00'), 'reservado', 'cobertura', 0.00, p.id, m.id, c.id, cob.id
FROM (SELECT 0 AS d UNION SELECT 2 UNION SELECT 4) n
JOIN pacientes p ON p.dni = '32999000'
JOIN medicos m ON m.matricula = 'MN-10201'
JOIN consultorios c ON c.numero = '1'
JOIN coberturas cob ON cob.nombre = 'Galeno';

INSERT INTO turnos (fecha_hora, estado, modalidad_pago, importe, id_paciente, id_medico, id_consultorio, id_cobertura)
SELECT CONCAT(DATE_ADD(@dia_inicio, INTERVAL n.d DAY), ' 14:00:00'), 'confirmado', 'cobertura', 0.00, p.id, m.id, c.id, cob.id
FROM (SELECT 0 AS d UNION SELECT 1 UNION SELECT 2 UNION SELECT 3 UNION SELECT 4 UNION SELECT 5) n
JOIN pacientes p ON p.dni = '42123456'
JOIN medicos m ON m.matricula = 'MN-10202'
JOIN consultorios c ON c.numero = '1'
JOIN coberturas cob ON cob.nombre = 'OSDE';

INSERT INTO turnos (fecha_hora, estado, modalidad_pago, importe, id_paciente, id_medico, id_consultorio, id_cobertura)
SELECT CONCAT(DATE_ADD(@dia_inicio, INTERVAL n.d DAY), ' 15:00:00'), IF(n.d % 3 = 0, 'cancelado', 'reservado'), 'particular', 18000.00, p.id, m.id, c.id, NULL
FROM (SELECT 0 AS d UNION SELECT 1 UNION SELECT 2 UNION SELECT 3 UNION SELECT 4 UNION SELECT 5) n
JOIN pacientes p ON p.dni = '29888777'
JOIN medicos m ON m.matricula = 'MN-10202'
JOIN consultorios c ON c.numero = '1';

INSERT INTO turnos (fecha_hora, estado, modalidad_pago, importe, id_paciente, id_medico, id_consultorio, id_cobertura)
SELECT CONCAT(DATE_ADD(@dia_inicio, INTERVAL n.d DAY), ' 09:00:00'), 'atendido', 'cobertura', 0.00, p.id, m.id, c.id, cob.id
FROM (SELECT 0 AS d UNION SELECT 1 UNION SELECT 2 UNION SELECT 3 UNION SELECT 4 UNION SELECT 5) n
JOIN pacientes p ON p.dni = '38444555'
JOIN medicos m ON m.matricula = 'MN-10203'
JOIN consultorios c ON c.numero = '2'
JOIN coberturas cob ON cob.nombre = 'Swiss Medical';

INSERT INTO turnos (fecha_hora, estado, modalidad_pago, importe, id_paciente, id_medico, id_consultorio, id_cobertura)
SELECT CONCAT(DATE_ADD(@dia_inicio, INTERVAL n.d DAY), ' 11:00:00'), 'confirmado', 'cobertura', 0.00, p.id, m.id, c.id, cob.id
FROM (SELECT 0 AS d UNION SELECT 1 UNION SELECT 2 UNION SELECT 3 UNION SELECT 4) n
JOIN pacientes p ON p.dni = '40777888'
JOIN medicos m ON m.matricula = 'MN-10203'
JOIN consultorios c ON c.numero = '2'
JOIN coberturas cob ON cob.nombre = 'OSDE';

INSERT INTO turnos (fecha_hora, estado, modalidad_pago, importe, id_paciente, id_medico, id_consultorio, id_cobertura)
SELECT CONCAT(DATE_ADD(@dia_inicio, INTERVAL n.d DAY), ' 08:00:00'), 'atendido', 'particular', 15000.00, p.id, m.id, c.id, NULL
FROM (SELECT 0 AS d UNION SELECT 1 UNION SELECT 2 UNION SELECT 3 UNION SELECT 4) n
JOIN pacientes p ON p.dni = '32999000'
JOIN medicos m ON m.matricula = 'MN-10204'
JOIN consultorios c ON c.numero = '3';

INSERT INTO turnos (fecha_hora, estado, modalidad_pago, importe, id_paciente, id_medico, id_consultorio, id_cobertura)
SELECT CONCAT(DATE_ADD(@dia_inicio, INTERVAL n.d DAY), ' 10:00:00'), 'reservado', 'cobertura', 0.00, p.id, m.id, c.id, cob.id
FROM (SELECT 0 AS d UNION SELECT 2 UNION SELECT 4) n
JOIN pacientes p ON p.dni = '42123456'
JOIN medicos m ON m.matricula = 'MN-10204'
JOIN consultorios c ON c.numero = '3'
JOIN coberturas cob ON cob.nombre = 'Galeno';

INSERT INTO turnos (fecha_hora, estado, modalidad_pago, importe, id_paciente, id_medico, id_consultorio, id_cobertura)
SELECT CONCAT(DATE_ADD(@dia_inicio, INTERVAL n.d DAY), ' 15:00:00'), 'confirmado', 'particular', 20000.00, p.id, m.id, c.id, NULL
FROM (SELECT 0 AS d UNION SELECT 1 UNION SELECT 2 UNION SELECT 3 UNION SELECT 4 UNION SELECT 5) n
JOIN pacientes p ON p.dni = '29888777'
JOIN medicos m ON m.matricula = 'MN-10205'
JOIN consultorios c ON c.numero = '4';

INSERT INTO turnos (fecha_hora, estado, modalidad_pago, importe, id_paciente, id_medico, id_consultorio, id_cobertura)
SELECT CONCAT(DATE_ADD(@dia_inicio, INTERVAL n.d DAY), ' 18:00:00'), 'reservado', 'cobertura', 0.00, p.id, m.id, c.id, cob.id
FROM (SELECT 0 AS d UNION SELECT 1 UNION SELECT 3) n
JOIN pacientes p ON p.dni = '35111222'
JOIN medicos m ON m.matricula = 'MN-10205'
JOIN consultorios c ON c.numero = '4'
JOIN coberturas cob ON cob.nombre = 'OSDE';