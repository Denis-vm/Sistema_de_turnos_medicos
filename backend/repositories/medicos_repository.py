from backend.db import ejecutar_consulta


def listar_medicos():
    sql = """
        SELECT id, matricula, nombre, apellido, id_especialidades
        FROM medicos
        WHERE activo = 1
    """

    return ejecutar_consulta(sql)


def obtener_medico_por_id(id_medico):
    sql = """
        SELECT id, matricula, nombre, apellido, id_especialidades
        FROM medicos
        WHERE id = %s AND activo = 1
    """

    return ejecutar_consulta(sql, (id_medico,), obtener_uno=True)


def listar_medicos_por_especialidad(
    id_especialidad,
    id_cobertura=None,
    particular=False
):
    if id_cobertura is not None:
        sql = """
            SELECT
                m.id,
                m.matricula,
                m.nombre,
                m.apellido,
                m.id_especialidades
            FROM medicos m
            INNER JOIN medico_cobertura mc
                ON m.id = mc.id_medico
            INNER JOIN coberturas c
                ON mc.id_cobertura = c.id
            WHERE m.id_especialidades = %s
              AND m.activo = 1
              AND c.activa = 1
              AND c.id = %s
        """

        parametros = (id_especialidad, id_cobertura)

    elif particular:
        sql = """
            SELECT
                id,
                matricula,
                nombre,
                apellido,
                id_especialidades
            FROM medicos
            WHERE id_especialidades = %s
              AND activo = 1
              AND acepta_particular = 1
        """

        parametros = (id_especialidad,)

    else:
        sql = """
            SELECT
                id,
                matricula,
                nombre,
                apellido,
                id_especialidades
            FROM medicos
            WHERE id_especialidades = %s
              AND activo = 1
        """

        parametros = (id_especialidad,)

    return ejecutar_consulta(sql, parametros)


def obtener_agenda_medico(id_medico):
    sql = """
        SELECT
            a.id,
            a.dia_semana,
            CAST(a.hora_inicio AS CHAR) AS hora_inicio,
            CAST(a.hora_fin AS CHAR) AS hora_fin,
            a.duracion_turno,
            a.id_consultorio
        FROM agenda a
        WHERE a.id_medico = %s
        ORDER BY a.id
    """

    return ejecutar_consulta(sql, (id_medico,))

# Crear un médico en la base de datos
def crear_medico(matricula, nombre, apellido, id_especialidades,
                dni, fecha_nacimiento, email, telefono):

    sql = """
        INSERT INTO medicos (
            matricula,
            nombre,
            apellido,
            id_especialidades,
            dni,
            fecha_nacimiento,
            email,
            telefono
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """

    datos = (
        matricula,
        nombre,
        apellido,
        id_especialidades,
        dni,
        fecha_nacimiento,
        email,
        telefono
    )

    return ejecutar_consulta(sql, datos, modificar=True)


# Buscar un médico por su matrícula
def buscar_medico_por_matricula(matricula):
    sql = """
        SELECT id
        FROM medicos
        WHERE matricula = %s
    """

    return ejecutar_consulta(sql, (matricula,), obtener_uno=True)


# Buscar un médico por su DNI
def buscar_medico_por_dni(dni):

    sql = """
        SELECT id
        FROM medicos
        WHERE dni = %s
    """

    return ejecutar_consulta(
        sql,
        (dni,),
        obtener_uno=True
    )


# Comprobar si existe una especialidad
def buscar_especialidad_por_id(id_especialidad):
    sql = """
        SELECT id
        FROM especialidades
        WHERE id = %s
    """

    return ejecutar_consulta(sql, (id_especialidad,), obtener_uno=True)


# Modificar los datos de un médico
def modificar_medico(id_medico, datos):

    campos = ["matricula", "nombre", "apellido", "id_especialidades"]

    cambios = []
    valores = []

    for campo in campos:
        if campo in datos:
            cambios.append(campo + " = %s")
            valores.append(datos[campo])

    if not cambios:
        return 0

    sql = "UPDATE medicos SET " + ", ".join(cambios)
    sql += " WHERE id = %s AND activo = 1"

    valores.append(id_medico)

    return ejecutar_consulta(sql, tuple(valores), modificar=True)


# Desactivar un médico en la base de datos
def desactivar_medico(id_medico):
    sql = """
        UPDATE medicos
        SET activo = 0
        WHERE id = %s AND activo = 1
    """

    return ejecutar_consulta(sql, (id_medico,), modificar=True)

