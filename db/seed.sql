SET NAMES utf8mb4;
USE centro_medico;

INSERT INTO especialidades (nombre, descripcion) VALUES
('Clinica Medica', 'Atencion primaria y diagnostico general de adultos'),
('Cardiologia', 'Diagnostico y tratamiento de enfermedades del corazon y sistema circulatorio'),
('Pediatria', 'Atencion medica integral de ninios y adolescentes'),
('Ginecologia', 'Salud del sistema reproductor femenino y atencion de la mujer'),
('Psicologia', 'Evaluacion, prevencion y tratamiento de la salud mental'),
('Traumatologia', 'Tratamiento de lesiones oseas, articulares y musculares'),
('Dermatologia', 'Cuidado, prevencion y tratamiento de afecciones de la piel'),
('Oftalmologia', 'Cuidado de la salud visual y enfermedades oculares');

-- Datos coberturas
INSERT INTO coberturas (nombre, descripcion, activa, aceptada_por_clinica) VALUES
('OSDE', 'Cobertura médica OSDE', 1, 1),
('Galeno', 'Cobertura médica Galeno', 1, 1),
('Swiss Medical', 'Cobertura médica Swiss Medical', 1, 1),
('Particular', 'Atención sin cobertura médica', 1, 1);

-- Datos consultorios
INSERT INTO consultorios (numero, piso) VALUES
(1, 'Planta baja'),
(2, 'Primer piso'),
(3, 'Primer piso'),
(4, 'Segundo piso');

INSERT INTO consultorios (numero, piso)
SELECT * FROM (
    SELECT '1' AS numero, 'Planta baja' AS piso
    UNION ALL SELECT '2', 'Primer piso'
    UNION ALL SELECT '3', 'Primer piso'
    UNION ALL SELECT '4', 'Segundo piso'
) AS tmp
WHERE NOT EXISTS (SELECT 1 FROM consultorios LIMIT 1);

-- Consultorios adicionales para las pruebas.
INSERT INTO consultorios (numero, piso)
SELECT '5', 'Segundo piso'
WHERE NOT EXISTS (
    SELECT 1 FROM consultorios WHERE numero = '5'
);

INSERT INTO consultorios (numero, piso)
SELECT '6', 'Tercer piso'
WHERE NOT EXISTS (
    SELECT 1 FROM consultorios WHERE numero = '6'
);

INSERT INTO medicos (matricula, nombre, apellido, dni, fecha_nacimiento, email, telefono, activo, id_especialidades) VALUES
('MN-10201', 'Juan', 'Pérez', '28456123', '1980-05-14', 'jperez@clinica.com', '1145678901', 1, (SELECT id FROM especialidades WHERE nombre = 'Cardiologia' LIMIT 1)),
('MN-10202', 'Laura', 'Gómez', '31789456', '1985-09-22', 'lgomez@clinica.com', '1145678902', 1, (SELECT id FROM especialidades WHERE nombre = 'Cardiologia' LIMIT 1)),
('MN-10203', 'Martín', 'Rodríguez', '29123789', '1982-11-03', 'mrodriguez@clinica.com', '1145678903', 1, (SELECT id FROM especialidades WHERE nombre = 'Pediatria' LIMIT 1)),
('MN-10204', 'Valeria', 'Sánchez', '33456789', '1987-04-18', 'vsanchez@clinica.com', '1145678904', 1, (SELECT id FROM especialidades WHERE nombre = 'Clinica Medica' LIMIT 1)),
('MN-10205', 'Diego', 'Fernández', '27987654', '1979-08-30', 'dfernandez@clinica.com', '1145678905', 1, (SELECT id FROM especialidades WHERE nombre = 'Dermatologia' LIMIT 1))
ON DUPLICATE KEY UPDATE nombre = VALUES(nombre), apellido = VALUES(apellido), activo = 1;



-- Medicos adicionales para las pruebas.
INSERT INTO medicos (
    matricula, nombre, apellido, dni, fecha_nacimiento,
    email, telefono, activo, id_especialidades
) VALUES
('MN-10206', 'Carolina', 'Ruiz', '28560121', '1984-06-12', 'carolina.ruiz@clinica.com', '1145678906', 1,
    (SELECT id FROM especialidades WHERE nombre = 'Cardiologia' LIMIT 1)),

('MN-10207', 'Mariana', 'Torres', '32650122', '1988-02-15', 'mariana.torres@clinica.com', '1145678907', 1,
    (SELECT id FROM especialidades WHERE nombre = 'Pediatria' LIMIT 1)),

('MN-10208', 'Pablo', 'Moreno', '30150123', '1983-10-20', 'pablo.moreno@clinica.com', '1145678908', 1,
    (SELECT id FROM especialidades WHERE nombre = 'Clinica Medica' LIMIT 1)),

('MN-10209', 'Lucía', 'Herrera', '33750124', '1989-07-08', 'lucia.herrera@clinica.com', '1145678909', 1,
    (SELECT id FROM especialidades WHERE nombre = 'Ginecologia' LIMIT 1)),

('MN-10210', 'Natalia', 'Vega', '31450125', '1986-04-17', 'natalia.vega@clinica.com', '1145678910', 1,
    (SELECT id FROM especialidades WHERE nombre = 'Ginecologia' LIMIT 1)),

('MN-10211', 'Andrés', 'Silva', '29550126', '1981-09-23', 'andres.silva@clinica.com', '1145678911', 1,
    (SELECT id FROM especialidades WHERE nombre = 'Psicologia' LIMIT 1)),

('MN-10212', 'Tomás', 'Castro', '34550127', '1990-11-05', 'tomas.castro@clinica.com', '1145678912', 1,
    (SELECT id FROM especialidades WHERE nombre = 'Traumatologia' LIMIT 1)),

('MN-10213', 'Paula', 'Navarro', '32350128', '1987-01-29', 'paula.navarro@clinica.com', '1145678913', 1,
    (SELECT id FROM especialidades WHERE nombre = 'Oftalmologia' LIMIT 1))

ON DUPLICATE KEY UPDATE
    nombre = VALUES(nombre),
    apellido = VALUES(apellido),
    activo = 1;


-- Asociar medicos con las obras sociales que aceptan.
-- Todos los medicos aceptan particular por defecto.

INSERT INTO medico_cobertura (id_medico, id_cobertura)
SELECT m.id, c.id
FROM medicos m
JOIN coberturas c ON (
    -- OSDE
    (
        c.nombre = 'OSDE'
        AND m.matricula IN (
            'MN-10201', 'MN-10202', 'MN-10203',
            'MN-10205', 'MN-10208', 'MN-10209',
            'MN-10211', 'MN-10212', 'MN-10213'
        )
    )

    OR

    -- Galeno
    (
        c.nombre = 'Galeno'
        AND m.matricula IN (
            'MN-10201', 'MN-10204', 'MN-10205',
            'MN-10206', 'MN-10207', 'MN-10210',
            'MN-10211', 'MN-10212', 'MN-10213'
        )
    )

    OR

    -- Swiss Medical
    (
        c.nombre = 'Swiss Medical'
        AND m.matricula IN (
            'MN-10201', 'MN-10203', 'MN-10205',
            'MN-10206', 'MN-10208', 'MN-10209',
            'MN-10210', 'MN-10211', 'MN-10212',
            'MN-10213'
        )
    )
)
WHERE NOT EXISTS (
    SELECT 1
    FROM medico_cobertura mc
    WHERE mc.id_medico = m.id
      AND mc.id_cobertura = c.id
);


INSERT INTO pacientes (dni, nombre, apellido, email, fecha_nacimiento, telefono) VALUES
('35111222', 'Carlos', 'López', 'carlos.lopez@mail.com', '1990-03-10', '1155551111'),
('38444555', 'María', 'Fernández', 'maria.f@mail.com', '1994-07-19', '1155552222'),
('40777888', 'Sofía', 'Martínez', 'sofia.m@mail.com', '1998-12-01', '1155553333'),
('32999000', 'Lucas', 'Gutiérrez', 'lucas.g@mail.com', '1988-06-25', '1155554444'),
('42123456', 'Camila', 'Romero', 'camila.r@mail.com', '2001-01-15', '1155555555'),
('29888777', 'Jorge', 'Méndez', 'jorge.m@mail.com', '1983-10-08', '1155556666')
ON DUPLICATE KEY UPDATE nombre = VALUES(nombre), apellido = VALUES(apellido);


-- Reorganizar las agendas de los medicos de prueba
DELETE FROM agenda
WHERE id_medico IN (
    SELECT id FROM medicos
    WHERE matricula IN (
        'MN-10201', 'MN-10202', 'MN-10203',
        'MN-10204', 'MN-10205', 'MN-10206',
        'MN-10207', 'MN-10208', 'MN-10209',
        'MN-10210', 'MN-10211', 'MN-10212',
        'MN-10213'
    )
);

-- Crear agendas de 30 minutos.
INSERT INTO agenda (
    dia_semana,
    hora_inicio,
    hora_fin,
    duracion_turno,
    id_medico,
    id_consultorio
)
SELECT
    dias.dia,
    horarios.hora_inicio,
    horarios.hora_fin,
    30,
    m.id,
    c.id
FROM (
    -- Lunes, miercoles y viernes.
    SELECT 'MN-10201' AS matricula, '08:00:00' AS hora_inicio,
           '13:00:00' AS hora_fin, '1' AS consultorio, 'A' AS grupo
    UNION ALL SELECT 'MN-10202', '14:00:00', '20:00:00', '1', 'A'
    UNION ALL SELECT 'MN-10203', '08:00:00', '13:00:00', '2', 'A'
    UNION ALL SELECT 'MN-10207', '13:00:00', '20:00:00', '2', 'A'
    UNION ALL SELECT 'MN-10204', '08:00:00', '13:00:00', '3', 'A'
    UNION ALL SELECT 'MN-10208', '13:00:00', '20:00:00', '3', 'A'
    UNION ALL SELECT 'MN-10209', '08:00:00', '13:00:00', '4', 'A'
    UNION ALL SELECT 'MN-10205', '14:00:00', '20:00:00', '4', 'A'

    -- Martes, jueves y sabado.
    UNION ALL SELECT 'MN-10206', '08:00:00', '13:00:00', '1', 'B'
    UNION ALL SELECT 'MN-10211', '08:00:00', '13:00:00', '2', 'B'
    UNION ALL SELECT 'MN-10212', '08:00:00', '13:00:00', '3', 'B'
    UNION ALL SELECT 'MN-10210', '08:00:00', '13:00:00', '4', 'B'
    UNION ALL SELECT 'MN-10213', '14:00:00', '20:00:00', '4', 'B'
) AS horarios
JOIN medicos m
    ON m.matricula = horarios.matricula
JOIN consultorios c
    ON c.numero = horarios.consultorio
JOIN (
    SELECT 'Lunes' AS dia, 'A' AS grupo
    UNION ALL SELECT 'Miercoles', 'A'
    UNION ALL SELECT 'Viernes', 'A'
    UNION ALL SELECT 'Martes', 'B'
    UNION ALL SELECT 'Jueves', 'B'
    UNION ALL SELECT 'Sabado', 'B'
) AS dias
    ON dias.grupo = horarios.grupo;

-- Turnos ficticios para probar el sistema.
-- Se utilizan la semana anterior y la semana siguiente.

SET @lunes_anterior = DATE_SUB(
    CURDATE(),
    INTERVAL (WEEKDAY(CURDATE()) + 7) DAY
);

SET @lunes_proximo = DATE_ADD(
    CURDATE(),
    INTERVAL (7 - WEEKDAY(CURDATE())) DAY
);

-- Cargar turnos respetando las agendas y coberturas.
INSERT INTO turnos (
    fecha_hora,
    estado,
    modalidad_pago,
    importe,
    id_paciente,
    id_medico,
    id_consultorio,
    id_cobertura,
    horario_codigo_recepcionado
)
SELECT
    TIMESTAMP(
        DATE_ADD(
            IF(p.periodo = 'anterior', @lunes_anterior, @lunes_proximo),
            INTERVAL p.dia DAY
        ),
        CAST(p.hora AS TIME)
    ),
    p.estado,
    p.modalidad_pago,
    p.importe,
    pac.id,
    m.id,
    a.id_consultorio,
    c.id,

    CASE
        WHEN p.estado IN ('confirmado', 'atendido')
        THEN TIMESTAMP(
            DATE_ADD(
                IF(p.periodo = 'anterior', @lunes_anterior, @lunes_proximo),
                INTERVAL p.dia DAY
            ),
            CAST(p.hora AS TIME)
        ) - INTERVAL 5 MINUTE
        ELSE NULL
    END

FROM (
    -- Datos historicos: semana anterior.
    -- dia: 0=Lunes, 1=Martes, ... 5=Sabado.

    SELECT 'anterior' AS periodo, 0 AS dia,
           '08:30:00' AS hora, 'MN-10201' AS matricula,
           '35111222' AS dni, 'atendido' AS estado,
           'cobertura' AS modalidad_pago, 'OSDE' AS cobertura,
           0.00 AS importe

    UNION ALL SELECT 'anterior', 2, '09:00:00',
        'MN-10203', '38444555', 'ausente',
        'cobertura', 'Swiss Medical', 0.00

    UNION ALL SELECT 'anterior', 1, '09:00:00',
        'MN-10206', '40777888', 'atendido',
        'cobertura', 'Galeno', 0.00

    UNION ALL SELECT 'anterior', 3, '08:30:00',
        'MN-10210', '32999000', 'confirmado',
        'cobertura', 'Swiss Medical', 0.00

    UNION ALL SELECT 'anterior', 4, '15:00:00',
        'MN-10205', '29888777', 'atendido',
        'particular', NULL, 18000.00

    -- Reservas futuras: proxima semana.

    UNION ALL SELECT 'proximo', 0, '12:00:00',
        'MN-10201', '32999000', 'reservado',
        'cobertura', 'Galeno', 0.00

    UNION ALL SELECT 'proximo', 0, '19:30:00',
        'MN-10202', '29888777', 'reservado',
        'particular', NULL, 18000.00

    UNION ALL SELECT 'proximo', 2, '10:00:00',
        'MN-10203', '38444555', 'reservado',
        'cobertura', 'Swiss Medical', 0.00

    UNION ALL SELECT 'proximo', 4, '10:30:00',
        'MN-10204', '42123456', 'reservado',
        'cobertura', 'Galeno', 0.00

    UNION ALL SELECT 'proximo', 4, '19:30:00',
        'MN-10205', '35111222', 'reservado',
        'cobertura', 'OSDE', 0.00

    UNION ALL SELECT 'proximo', 1, '09:30:00',
        'MN-10206', '38444555', 'reservado',
        'cobertura', 'Swiss Medical', 0.00

    UNION ALL SELECT 'proximo', 0, '13:30:00',
        'MN-10207', '40777888', 'reservado',
        'cobertura', 'Galeno', 0.00

    UNION ALL SELECT 'proximo', 2, '19:30:00',
        'MN-10208', '42123456', 'reservado',
        'cobertura', 'OSDE', 0.00

    UNION ALL SELECT 'proximo', 0, '09:30:00',
        'MN-10209', '38444555', 'reservado',
        'cobertura', 'OSDE', 0.00

    UNION ALL SELECT 'proximo', 1, '10:00:00',
        'MN-10210', '32999000', 'reservado',
        'cobertura', 'Galeno', 0.00

    UNION ALL SELECT 'proximo', 3, '11:30:00',
        'MN-10211', '35111222', 'reservado',
        'cobertura', 'OSDE', 0.00

    UNION ALL SELECT 'proximo', 3, '08:30:00',
        'MN-10212', '38444555', 'reservado',
        'cobertura', 'Galeno', 0.00

    UNION ALL SELECT 'proximo', 5, '19:30:00',
        'MN-10213', '42123456', 'reservado',
        'cobertura', 'Swiss Medical', 0.00

    -- Cancelaciones para comprobar los estados.

    UNION ALL SELECT 'proximo', 2, '15:00:00',
        'MN-10202', '29888777', 'cancelado',
        'particular', NULL, 18000.00

) AS p

JOIN medicos m
    ON m.matricula = p.matricula

JOIN pacientes pac
    ON pac.dni = p.dni

JOIN agenda a
    ON a.id_medico = m.id
    AND a.dia_semana = ELT(
        p.dia + 1,
        'Lunes', 'Martes', 'Miercoles',
        'Jueves', 'Viernes', 'Sabado'
    )
    AND CAST(p.hora AS TIME) >= a.hora_inicio
    AND ADDTIME(CAST(p.hora AS TIME), '00:30:00') <= a.hora_fin
    AND a.duracion_turno = 30

LEFT JOIN coberturas c
    ON c.nombre = p.cobertura

WHERE (
    p.modalidad_pago = 'particular'
    OR EXISTS (
        SELECT 1
        FROM medico_cobertura mc
        WHERE mc.id_medico = m.id
          AND mc.id_cobertura = c.id
    )
)

AND NOT EXISTS (
    SELECT 1
    FROM turnos t
    WHERE t.id_medico = m.id
      AND t.fecha_hora = TIMESTAMP(
          DATE_ADD(
              IF(p.periodo = 'anterior', @lunes_anterior, @lunes_proximo),
              INTERVAL p.dia DAY
          ),
          CAST(p.hora AS TIME)
      )
);
