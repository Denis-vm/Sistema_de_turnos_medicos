from backend.db import get_connection
from datetime import datetime, date, timedelta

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


def existe_consultorio(id_consultorio):
    conexion = get_connection()
    cursor = conexion.cursor()

    consulta = "SELECT id FROM consultorios WHERE id = %s"

    cursor.execute(consulta, (id_consultorio,))
    consultorio = cursor.fetchone()

    cursor.close()
    conexion.close()

    return consultorio is not None


def crear_agenda(dia_semana, hora_inicio, hora_fin, duracion_turno, id_medico, id_consultorio):
    conexion = get_connection()
    cursor = conexion.cursor()

    consulta = """
        INSERT INTO agenda
        (dia_semana, hora_inicio, hora_fin, duracion_turno, id_medico, id_consultorio)
        VALUES (%s, %s, %s, %s, %s, %s)
    """

    datos = (dia_semana, hora_inicio, hora_fin, duracion_turno, id_medico, id_consultorio)

    cursor.execute(consulta, datos)
    conexion.commit()

    id_nuevo = cursor.lastrowid

    cursor.close()
    conexion.close()

    return id_nuevo



def hay_superposicion(dia_semana, hora_inicio, hora_fin, id_medico, id_consultorio, id_excluir=None):
    conexion = get_connection()
    cursor = conexion.cursor()

    consulta = """
        SELECT id FROM agenda
        WHERE dia_semana = %s
        AND (id_medico = %s OR id_consultorio = %s)
        AND hora_inicio < %s
        AND hora_fin > %s
    """

    datos = [dia_semana, id_medico, id_consultorio, hora_fin, hora_inicio]

    if id_excluir is not None:
        consulta += " AND id != %s"
        datos.append(id_excluir)

    cursor.execute(consulta, datos)
    resultado = cursor.fetchone()

    cursor.close()
    conexion.close()

    return resultado is not None


def modificar_agenda(id_agenda, datos):
    campos = ["dia_semana", "hora_inicio", "hora_fin",
              "duracion_turno", "id_medico", "id_consultorio"]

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

#
def obtener_disponibilidad_medico(id_medico, fecha):
    conexion = get_connection()
    cursor = conexion.cursor(dictionary=True)

    # Convertimos el número del día en su nombre en español.
    dias_semana = [
        "Lunes",
        "Martes",
        "Miercoles",
        "Jueves",
        "Viernes",
        "Sabado",
        "Domingo"
    ]

    dia_semana = dias_semana[fecha.weekday()]

    # Buscamos las agendas del médico para ese día.
    consulta_agenda = """
        SELECT id, hora_inicio, hora_fin, duracion_turno, id_consultorio
        FROM agenda
        WHERE id_medico = %s
          AND dia_semana = %s
        ORDER BY hora_inicio
    """

    cursor.execute(consulta_agenda, (id_medico, dia_semana))
    agendas = cursor.fetchall()

    # Buscamos los turnos que ya ocupan horarios de ese médico.
    consulta_turnos = """
        SELECT fecha_hora
        FROM turnos
        WHERE id_medico = %s
          AND DATE(fecha_hora) = %s
          AND estado IN ('reservado', 'confirmado', 'atendido', 'ausente')
    """

    cursor.execute(consulta_turnos, (id_medico, fecha))
    turnos_ocupados = cursor.fetchall()

    # Guardamos las horas ocupadas para compararlas.
    horas_ocupadas = {
        turno["fecha_hora"].strftime("%H:%M:%S")
        for turno in turnos_ocupados
    }

    horarios_disponibles = []

    for agenda in agendas:

        hora_inicio = agenda["hora_inicio"]
        hora_fin = agenda["hora_fin"]
        duracion = agenda["duracion_turno"]

        # Generamos horarios según la duración definida por el médico.
        horario_actual = datetime.strptime(str(hora_inicio), "%H:%M:%S")
        horario_fin = datetime.strptime(str(hora_fin), "%H:%M:%S")

        while horario_actual + timedelta(minutes=duracion) <= horario_fin:

            hora = horario_actual.strftime("%H:%M:%S")

            if hora not in horas_ocupadas:

                fecha_hora = datetime.combine(
                    fecha,
                    horario_actual.time()
                )

                horarios_disponibles.append({
                    "fecha_hora": fecha_hora.strftime("%Y-%m-%d %H:%M:%S"),
                    "hora": horario_actual.strftime("%H:%M"),
                    "id_agenda": agenda["id"],
                    "id_consultorio": agenda["id_consultorio"]
                })

            horario_actual += timedelta(minutes=duracion)

    cursor.close()
    conexion.close()

    return horarios_disponibles
