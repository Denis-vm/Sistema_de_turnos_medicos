from backend.db import get_connection
from datetime import datetime, date, timedelta


# LISTAR TODAS LAS AGENDAS
def listar_agendas():
    conexion = get_connection()
    cursor = conexion.cursor(dictionary=True)

    consulta = """
        SELECT id,
               CAST(fecha_hora_inicio AS CHAR) AS fecha_hora_inicio,
               CAST(fecha_hora_fin AS CHAR) AS fecha_hora_fin,
               duracion_turno,
               id_medico,
               id_consultorio
        FROM agenda
        ORDER BY fecha_hora_inicio
    """

    cursor.execute(consulta)
    agendas = cursor.fetchall()

    cursor.close()
    conexion.close()

    return agendas


# OBTENER UNA AGENDA POR SU ID
def obtener_agenda_por_id(id_agenda):
    conexion = get_connection()
    cursor = conexion.cursor(dictionary=True)

    consulta = """
        SELECT id,
               CAST(fecha_hora_inicio AS CHAR) AS fecha_hora_inicio,
               CAST(fecha_hora_fin AS CHAR) AS fecha_hora_fin,
               duracion_turno,
               id_medico,
               id_consultorio
        FROM agenda
        WHERE id = %s
    """

    cursor.execute(consulta, (id_agenda,))
    agenda = cursor.fetchone()

    cursor.close()
    conexion.close()

    return agenda


# COMPROBAR SI EXISTE EL CONSULTORIO
def existe_consultorio(id_consultorio):
    conexion = get_connection()
    cursor = conexion.cursor()

    consulta = """
        SELECT id
        FROM consultorios
        WHERE id = %s
    """

    cursor.execute(consulta, (id_consultorio,))
    consultorio = cursor.fetchone()

    cursor.close()
    conexion.close()

    return consultorio is not None


# COMPROBAR SI EXISTE UNA SUPERPOSICION DE HORARIOS
def hay_superposicion(
    fecha_hora_inicio,
    fecha_hora_fin,
    id_medico,
    id_consultorio,
    id_excluir=None
):
    conexion = get_connection()
    cursor = conexion.cursor()

    consulta = """
        SELECT id
        FROM agenda
        WHERE (id_medico = %s OR id_consultorio = %s)
          AND fecha_hora_inicio < %s
          AND fecha_hora_fin > %s
    """

    datos = [
        id_medico,
        id_consultorio,
        fecha_hora_fin,
        fecha_hora_inicio
    ]

    if id_excluir is not None:
        consulta += " AND id != %s"
        datos.append(id_excluir)

    cursor.execute(consulta, datos)
    resultado = cursor.fetchone()

    cursor.close()
    conexion.close()

    return resultado is not None


# CREAR UNA AGENDA
def crear_agenda(
    fecha_hora_inicio,
    fecha_hora_fin,
    duracion_turno,
    id_medico,
    id_consultorio
):
    conexion = get_connection()
    cursor = conexion.cursor()

    consulta = """
        INSERT INTO agenda
        (
            fecha_hora_inicio,
            fecha_hora_fin,
            duracion_turno,
            id_medico,
            id_consultorio
        )
        VALUES (%s, %s, %s, %s, %s)
    """

    datos = (
        fecha_hora_inicio,
        fecha_hora_fin,
        duracion_turno,
        id_medico,
        id_consultorio
    )

    cursor.execute(consulta, datos)
    conexion.commit()

    id_nuevo = cursor.lastrowid

    cursor.close()
    conexion.close()

    return id_nuevo


# MODIFICAR UNA AGENDA
def modificar_agenda(id_agenda, datos):
    campos = [
        "fecha_hora_inicio",
        "fecha_hora_fin",
        "duracion_turno",
        "id_medico",
        "id_consultorio"
    ]

    cambios = []
    valores = []

    for campo in campos:
        if campo in datos:
            cambios.append(campo + " = %s")
            valores.append(datos[campo])

    if not cambios:
        return False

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


# OBTENER LOS HORARIOS DISPONIBLES DE UN MEDICO PARA UNA FECHA
def obtener_disponibilidad_medico(id_medico, fecha):

    conexion = get_connection()
    cursor = conexion.cursor(dictionary=True)

    # Buscamos las agendas concretas del médico para esa fecha.
    consulta_agenda = """
        SELECT id,
               fecha_hora_inicio,
               fecha_hora_fin,
               duracion_turno,
               id_consultorio
        FROM agenda
        WHERE id_medico = %s
          AND DATE(fecha_hora_inicio) = %s
        ORDER BY fecha_hora_inicio
    """

    cursor.execute(consulta_agenda, (id_medico, fecha))
    agendas = cursor.fetchall()

    # Buscamos los turnos que ya están ocupados ese día.
    consulta_turnos = """
            SELECT t.fecha_hora,
                a.duracion_turno
            FROM turnos t
            JOIN agenda a
            ON a.id_medico = t.id_medico
            AND a.id_consultorio = t.id_consultorio
            AND t.fecha_hora >= a.fecha_hora_inicio
            AND t.fecha_hora < a.fecha_hora_fin
            WHERE t.id_medico = %s
            AND DATE(t.fecha_hora) = %s
            AND t.estado IN (
                'reservado',
                'confirmado',
                'atendido',
                'ausente'
            )
    """

    cursor.execute(consulta_turnos, (id_medico, fecha))
    turnos_ocupados = cursor.fetchall()



    horarios_disponibles = []

    for agenda in agendas:

        # Obtenemos el comienzo y el final de la disponibilidad.
        horario_actual = agenda["fecha_hora_inicio"]
        horario_fin = agenda["fecha_hora_fin"]

        duracion = agenda["duracion_turno"]

        # Generamos los horarios según la duración configurada.
        while horario_actual + timedelta(minutes=duracion) <= horario_fin:

            horario_fin_turno = horario_actual + timedelta(minutes=duracion)

            # Comprobamos si el horario se superpone con un turno ocupado.
            ocupado = False

            for turno in turnos_ocupados:

                inicio_ocupado = turno["fecha_hora"]
                fin_ocupado = inicio_ocupado + timedelta(
                    minutes=turno["duracion_turno"]
                )
                
                if (
                    horario_actual < fin_ocupado
                    and horario_fin_turno > inicio_ocupado
                ):
                    ocupado = True
                    break

            # Si no está ocupado, lo agregamos a la lista.
            if not ocupado:

                horarios_disponibles.append({
                    "fecha_hora": horario_actual.strftime("%Y-%m-%d %H:%M:%S"),
                    "hora": horario_actual.strftime("%H:%M"),
                    "id_agenda": agenda["id"],
                    "id_consultorio": agenda["id_consultorio"]
                })

            horario_actual += timedelta(minutes=duracion)

    cursor.close()
    conexion.close()

    return horarios_disponibles


# OBTENER LA DISPONIBILIDAD DE UN MEDICO PARA VARIOS DIAS
def obtener_disponibilidad_medico_rango(id_medico, fecha_inicio, cantidad_dias=14):

    conexion = get_connection()
    cursor = conexion.cursor(dictionary=True)

    try:
        # Definimos el inicio y el final del periodo.
        desde = datetime.combine(fecha_inicio, datetime.min.time())
        hasta = datetime.combine(
            fecha_inicio + timedelta(days=cantidad_dias),
            datetime.min.time()
        )

        # Buscamos todas las agendas del médico en ese periodo.
        consulta_agendas = """
            SELECT
                id,
                fecha_hora_inicio,
                fecha_hora_fin,
                duracion_turno,
                id_consultorio
            FROM agenda
            WHERE id_medico = %s
              AND fecha_hora_inicio >= %s
              AND fecha_hora_inicio < %s
            ORDER BY fecha_hora_inicio
        """

        cursor.execute(consulta_agendas, (id_medico, desde, hasta))
        agendas = cursor.fetchall()

        # Buscamos todos los turnos ocupados del mismo periodo.
        consulta_turnos = """
            SELECT
                t.fecha_hora,
                a.id AS id_agenda,
                a.duracion_turno
            FROM turnos t
            INNER JOIN agenda a
                ON a.id_medico = t.id_medico
                AND a.id_consultorio = t.id_consultorio
                AND t.fecha_hora >= a.fecha_hora_inicio
                AND t.fecha_hora < a.fecha_hora_fin
            WHERE t.id_medico = %s
              AND t.fecha_hora >= %s
              AND t.fecha_hora < %s
              AND t.estado IN (
                  'reservado',
                  'confirmado',
                  'atendido',
                  'ausente'
              )
        """

        cursor.execute(consulta_turnos, (id_medico, desde, hasta))
        turnos_ocupados = cursor.fetchall()

        # Agrupamos los turnos ocupados por agenda.
        ocupados_por_agenda = {}

        for turno in turnos_ocupados:
            id_agenda = turno["id_agenda"]

            if id_agenda not in ocupados_por_agenda:
                ocupados_por_agenda[id_agenda] = []

            ocupados_por_agenda[id_agenda].append(turno)

        # Generamos los horarios disponibles.
        dias_disponibles = {}

        for agenda in agendas:

            horario_actual = agenda["fecha_hora_inicio"]
            horario_fin = agenda["fecha_hora_fin"]
            duracion = agenda["duracion_turno"]

            turnos_del_dia = ocupados_por_agenda.get(
                agenda["id"],
                []
            )

            while horario_actual + timedelta(minutes=duracion) <= horario_fin:

                horario_fin_turno = horario_actual + timedelta(
                    minutes=duracion
                )

                ocupado = False

                for turno in turnos_del_dia:

                    inicio_ocupado = turno["fecha_hora"]
                    fin_ocupado = inicio_ocupado + timedelta(
                        minutes=turno["duracion_turno"]
                    )

                    if (
                        horario_actual < fin_ocupado
                        and horario_fin_turno > inicio_ocupado
                    ):
                        ocupado = True
                        break

                if not ocupado:

                    fecha_texto = horario_actual.strftime("%Y-%m-%d")

                    if fecha_texto not in dias_disponibles:
                        dias_disponibles[fecha_texto] = []

                    dias_disponibles[fecha_texto].append({
                        "fecha_hora": horario_actual.strftime(
                            "%Y-%m-%d %H:%M:%S"
                        ),
                        "hora": horario_actual.strftime("%H:%M"),
                        "id_agenda": agenda["id"],
                        "id_consultorio": agenda["id_consultorio"]
                    })

                horario_actual += timedelta(minutes=duracion)

        # Convertimos el resultado al formato que utilizará el frontend.
        resultado = []

        for fecha, horarios in dias_disponibles.items():
            resultado.append({
                "fecha": fecha,
                "horarios": horarios
            })

        return resultado

    finally:
        cursor.close()
        conexion.close()
