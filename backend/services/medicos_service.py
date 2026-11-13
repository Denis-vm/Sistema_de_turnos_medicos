from backend.db import get_connection
from backend.routes import medicos

def listar_medicos():
    conexion = get_connection()
    cursor = conexion.cursor(dictionary=True)

    consulta = """
        SELECT id, matricula, nombre, apellido, id_especialidades
        FROM medicos
        WHERE activo = 1
    """

    cursor.execute(consulta)
    medicos = cursor.fetchall()

    cursor.close()
    conexion.close()

    return medicos


def obtener_medico_por_id(id_medico):
    conexion = get_connection()
    cursor = conexion.cursor(dictionary=True)

    consulta = """
        SELECT id, matricula, nombre, apellido, id_especialidades
        FROM medicos
        WHERE id = %s AND activo = 1
    """

    cursor.execute(consulta, (id_medico,))
    medico = cursor.fetchone()

    cursor.close()
    conexion.close()

    return medico


def crear_medico(matricula, nombre, apellido, id_especialidades):
    conexion = get_connection()
    cursor = conexion.cursor()

    consulta = """
        INSERT INTO medicos (matricula, nombre, apellido, id_especialidades)
        VALUES (%s, %s, %s, %s)
    """

    datos = (matricula, nombre, apellido, id_especialidades)

    cursor.execute(consulta, datos)
    conexion.commit()

    id_nuevo = cursor.lastrowid

    cursor.close()
    conexion.close()

    return id_nuevo


def modificar_medico(id_medico, datos):
    campos = ["matricula", "nombre", "apellido", "id_especialidades"]
    cambios = []
    valores = []

    for campo in campos:
        if campo in datos:
            cambios.append(campo + " = %s")
            valores.append(datos[campo])

    consulta = "UPDATE medicos SET " + ", ".join(cambios)
    consulta += " WHERE id = %s AND activo = 1"
    valores.append(id_medico)

    conexion = get_connection()
    cursor = conexion.cursor()
    cursor.execute(consulta, valores)
    conexion.commit()

    cursor.close()
    conexion.close()


def eliminar_medico(id_medico):
    conexion = get_connection()
    cursor = conexion.cursor()

    consulta = "UPDATE medicos SET activo = 0 WHERE id = %s"
    cursor.execute(consulta, (id_medico,))
    conexion.commit()

    cursor.close()
    conexion.close()


#def listar_medicos_por_especialidad(id_especialidad, id_cobertura=None, particular=False):
    """
    conexion = get_connection()
    cursor = conexion.cursor(dictionary=True)

    consulta = """
#        SELECT id, matricula, nombre, apellido, id_especialidades
#       FROM medicos
#      WHERE id_especialidades = %s AND activo = 1
    """

    cursor.execute(consulta, (id_especialidad,))
    medicos = cursor.fetchall()

    cursor.close()
    conexion.close()
    """
#    return medicos 

#Cambio de la función listar_medicos_por_especialidad para incluir filtros de cobertura y particular
def listar_medicos_por_especialidad(id_especialidad, id_cobertura=None, particular=False):
    conexion = get_connection()
    cursor = conexion.cursor(dictionary=True)

    if id_cobertura is not None:
        consulta = """
            SELECT m.id, m.matricula, m.nombre, m.apellido, m.id_especialidades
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

        cursor.execute(consulta, (id_especialidad, id_cobertura))

    elif particular:
        consulta = """
            SELECT id, matricula, nombre, apellido, id_especialidades
            FROM medicos
            WHERE id_especialidades = %s
              AND activo = 1
              AND acepta_particular = 1
        """

        cursor.execute(consulta, (id_especialidad,))

    else:
        consulta = """
            SELECT id, matricula, nombre, apellido, id_especialidades
            FROM medicos
            WHERE id_especialidades = %s
              AND activo = 1
        """

        cursor.execute(consulta, (id_especialidad,))

    medicos = cursor.fetchall()

    cursor.close()
    conexion.close()

    return medicos


def obtener_agenda_medico(id_medico):
    conexion = get_connection()
    cursor = conexion.cursor(dictionary=True)

    consulta = """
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

    cursor.execute(consulta, (id_medico,))
    agenda = cursor.fetchall()

    cursor.close()
    conexion.close()

    return agenda
