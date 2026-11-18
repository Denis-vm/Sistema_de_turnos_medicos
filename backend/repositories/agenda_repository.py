
from backend.db import get_connection


# GET /agenda
def listar_agendas():
    conexion = get_connection()
    cursor = conexion.cursor(dictionary=True)

    consulta = """
        SELECT id, dia_semana,
               CAST(hora_inicio AS CHAR) AS hora_inicio,
               CAST(hora_fin AS CHAR) AS hora_fin,
               duracion_turno, id_medico, id_consultorio
        FROM agenda
        ORDER BY id
    """

    cursor.execute(consulta)
    agendas = cursor.fetchall()

    cursor.close()
    conexion.close()

    return agendas


# GET /agenda/{id}
def obtener_agenda_por_id(id_agenda):
    conexion = get_connection()
    cursor = conexion.cursor(dictionary=True)

    consulta = """
        SELECT id, dia_semana,
               CAST(hora_inicio AS CHAR) AS hora_inicio,
               CAST(hora_fin AS CHAR) AS hora_fin,
               duracion_turno, id_medico, id_consultorio
        FROM agenda
        WHERE id = %s
    """

    cursor.execute(consulta, (id_agenda,))
    agenda = cursor.fetchone()

    cursor.close()
    conexion.close()

    return agenda


# Comprobar si existe un consultorio
def existe_consultorio(id_consultorio):
    conexion = get_connection()
    cursor = conexion.cursor()

    consulta = "SELECT id FROM consultorios WHERE id = %s"

    cursor.execute(consulta, (id_consultorio,))
    consultorio = cursor.fetchone()

    cursor.close()
    conexion.close()

    return consultorio is not None


# POST /agenda
def crear_agenda(dia_semana, hora_inicio, hora_fin,
                 duracion_turno, id_medico, id_consultorio):

    conexion = get_connection()
    cursor = conexion.cursor()

    consulta = """
        INSERT INTO agenda
        (dia_semana, hora_inicio, hora_fin, duracion_turno,
         id_medico, id_consultorio)
        VALUES (%s, %s, %s, %s, %s, %s)
    """

    datos = (
        dia_semana, hora_inicio, hora_fin,
        duracion_turno, id_medico, id_consultorio
    )

    cursor.execute(consulta, datos)
    conexion.commit()

    id_nuevo = cursor.lastrowid

    cursor.close()
    conexion.close()

    return id_nuevo


# Comprobar superposicion de horarios
def hay_superposicion(dia_semana, hora_inicio, hora_fin,
                      id_medico, id_consultorio, id_excluir=None):

    conexion = get_connection()
    cursor = conexion.cursor()

    consulta = """
        SELECT id FROM agenda
        WHERE dia_semana = %s
        AND (id_medico = %s OR id_consultorio = %s)
        AND hora_inicio < %s
        AND hora_fin > %s
    """

    datos = [
        dia_semana, id_medico, id_consultorio,
        hora_fin, hora_inicio
    ]

    if id_excluir is not None:
        consulta += " AND id != %s"
        datos.append(id_excluir)

    cursor.execute(consulta, datos)
    resultado = cursor.fetchone()

    cursor.close()
    conexion.close()

    return resultado is not None


# PATCH /agenda/{id}
def modificar_agenda(id_agenda, datos):
    campos = [
        "dia_semana", "hora_inicio", "hora_fin",
        "duracion_turno", "id_medico", "id_consultorio"
    ]

    cambios = []
    valores = []

    for campo in campos:
        if campo in datos:
            cambios.append(campo + " = %s")
            valores.append(datos[campo])

    consulta = "UPDATE agenda SET " + ", ".join(cambios)
    consulta += " WHERE id = %s"

    valores.append(id_agenda)

    conexion = get_connection()
    cursor = conexion.cursor()

    cursor.execute(consulta, valores)
    conexion.commit()

    cursor.close()
    conexion.close()
