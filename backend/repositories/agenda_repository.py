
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
    modificado = cursor.rowcount > 0

    cursor.close()
    conexion.close()
    return modificado


# Obtener agendas de un médico para un día
def obtener_agendas_por_medico_dia(id_medico, dia_semana):
    conexion = get_connection()
    cursor = conexion.cursor(dictionary=True)

    try:
        consulta = """
            SELECT
                id,
                hora_inicio,
                hora_fin,
                duracion_turno,
                id_consultorio
            FROM agenda
            WHERE id_medico = %s
              AND dia_semana = %s
            ORDER BY hora_inicio
        """
        cursor.execute(consulta, (id_medico, dia_semana))
        return cursor.fetchall()
    finally:
        cursor.close()
        conexion.close()


# Obtener turnos ocupados de un médico para una fecha
def obtener_turnos_ocupados_medico_fecha(id_medico, dia_semana, fecha):
    conexion = get_connection()
    cursor = conexion.cursor(dictionary=True)

    try:
        consulta = """
            SELECT
                t.fecha_hora,
                a.duracion_turno
            FROM turnos t
            INNER JOIN agenda a
                ON a.id_medico = t.id_medico
                AND a.id_consultorio = t.id_consultorio
                AND a.dia_semana = %s
            WHERE t.id_medico = %s
              AND DATE(t.fecha_hora) = %s
              AND t.estado IN (
                  'reservado', 'confirmado', 'atendido', 'ausente'
              )
        """
        cursor.execute(consulta, (dia_semana, id_medico, fecha))
        return cursor.fetchall()
    finally:
        cursor.close()
        conexion.close()