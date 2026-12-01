from backend.db import get_connection
from datetime import datetime, date, timedelta


DIAS_SEMANA = [
    "lunes",
    "martes",
    "miércoles",
    "jueves",
    "viernes",
    "sábado",
    "domingo"
]


# VALIDAR EL DIA DE LA SEMANA
def validar_dia_semana(dia_semana):
    return isinstance(dia_semana, str) and dia_semana in DIAS_SEMANA


# VALIDAR Y PREPARAR LOS HORARIOS
def validar_horarios(hora_inicio, hora_fin):

    try:
        inicio = datetime.strptime(hora_inicio, "%H:%M")
        fin = datetime.strptime(hora_fin, "%H:%M")

    except (ValueError, TypeError):
        return None, None, "Horario inválido. Usar HH:MM"

    if inicio >= fin:
        return None, None, "La hora de inicio debe ser anterior a la de fin"

    # Validar el horario de funcionamiento del centro.
    apertura = datetime.strptime("08:00", "%H:%M")
    cierre = datetime.strptime("20:00", "%H:%M")

    if inicio < apertura or fin > cierre:
     return None, None, "El centro médico atiende de 08:00 a 20:00"
    return (
        inicio.strftime("%H:%M:%S"),
        fin.strftime("%H:%M:%S"),
        None
    )


# LISTAR TODAS LAS AGENDAS
def listar_agendas():

    conexion = get_connection()
    cursor = conexion.cursor(dictionary=True)

    consulta = """
        SELECT
            id,
            dia_semana,
            CAST(hora_inicio AS CHAR) AS hora_inicio,
            CAST(hora_fin AS CHAR) AS hora_fin,
            duracion_turno,
            id_medico,
            id_consultorio
        FROM agenda
        ORDER BY
            FIELD(
                dia_semana,
                'lunes',
                'martes',
                'miércoles',
                'jueves',
                'viernes',
                'sábado',
                'domingo'
            ),
            hora_inicio
    """

    cursor.execute(consulta)
    agendas = cursor.fetchall()

    cursor.close()
    conexion.close()

    return agendas


# OBTENER UNA AGENDA POR ID
def obtener_agenda_por_id(id_agenda):

    conexion = get_connection()
    cursor = conexion.cursor(dictionary=True)

    consulta = """
        SELECT
            id,
            dia_semana,
            CAST(hora_inicio AS CHAR) AS hora_inicio,
            CAST(hora_fin AS CHAR) AS hora_fin,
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
    dia_semana,
    hora_inicio,
    hora_fin,
    id_medico,
    id_consultorio,
    id_excluir=None
):

    conexion = get_connection()
    cursor = conexion.cursor()

    consulta = """
        SELECT id
        FROM agenda
        WHERE dia_semana = %s
          AND (id_medico = %s OR id_consultorio = %s)
          AND hora_inicio < %s
          AND hora_fin > %s
    """

    datos = [
        dia_semana,
        id_medico,
        id_consultorio,
        hora_fin,
        hora_inicio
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
    dia_semana,
    hora_inicio,
    hora_fin,
    duracion_turno,
    id_medico,
    id_consultorio
):

    conexion = get_connection()
    cursor = conexion.cursor()

    consulta = """
        INSERT INTO agenda (
            dia_semana,
            hora_inicio,
            hora_fin,
            duracion_turno,
            id_medico,
            id_consultorio
        )
        VALUES (%s, %s, %s, %s, %s, %s)
    """

    datos = (
        dia_semana,
        hora_inicio,
        hora_fin,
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

    campos_permitidos = [
        "dia_semana",
        "hora_inicio",
        "hora_fin",
        "duracion_turno",
        "id_medico",
        "id_consultorio"
    ]

    cambios = []
    valores = []

    for campo in campos_permitidos:
        if campo in datos:
            cambios.append(f"{campo} = %s")
            valores.append(datos[campo])

    if not cambios:
        return False

    consulta = (
        "UPDATE agenda SET "
        + ", ".join(cambios)
        + " WHERE id = %s"
    )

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

    try:
        dia_semana = DIAS_SEMANA[fecha.weekday()]

        consulta_agenda = """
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

        cursor.execute(consulta_agenda, (id_medico, dia_semana))
        agendas = cursor.fetchall()

        consulta_turnos = """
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
                  'reservado',
                  'confirmado',
                  'atendido',
                  'ausente'
              )
        """

        cursor.execute(
            consulta_turnos,
            (dia_semana, id_medico, fecha)
        )

        turnos_ocupados = cursor.fetchall()

        horarios_disponibles = []

        for agenda in agendas:

            inicio = agenda["hora_inicio"]
            fin = agenda["hora_fin"]
            duracion = agenda["duracion_turno"]

            # Convertir timedelta a datetime.time si es necesario.
            if isinstance(inicio, timedelta):
                inicio = (datetime.min + inicio).time()

            if isinstance(fin, timedelta):
                fin = (datetime.min + fin).time()

            hora_actual = datetime.combine(fecha, inicio)
            horario_fin = datetime.combine(fecha, fin)

            while hora_actual + timedelta(minutes=duracion) <= horario_fin:

                fin_turno = hora_actual + timedelta(minutes=duracion)

                ocupado = False

                for turno in turnos_ocupados:

                    inicio_ocupado = turno["fecha_hora"]
                    fin_ocupado = inicio_ocupado + timedelta(
                        minutes=turno["duracion_turno"]
                    )

                    if (
                        hora_actual < fin_ocupado
                        and fin_turno > inicio_ocupado
                    ):
                        ocupado = True
                        break

                if not ocupado and hora_actual > datetime.now():

                    horarios_disponibles.append({
                        "fecha_hora": hora_actual.strftime(
                            "%Y-%m-%d %H:%M:%S"
                        ),
                        "hora": hora_actual.strftime("%H:%M"),
                        "id_agenda": agenda["id"],
                        "id_consultorio": agenda["id_consultorio"]
                    })

                hora_actual += timedelta(minutes=duracion)

        return horarios_disponibles

    finally:
        cursor.close()
        conexion.close()


# OBTENER LA DISPONIBILIDAD DE UN MEDICO PARA VARIOS DIAS
def obtener_disponibilidad_medico_rango(
    id_medico,
    fecha_inicio,
    cantidad_dias=14
):

    resultado = []

    for numero_dia in range(cantidad_dias):

        fecha = fecha_inicio + timedelta(days=numero_dia)

        horarios = obtener_disponibilidad_medico(id_medico, fecha)

        if horarios:
            resultado.append({
                "fecha": fecha.strftime("%Y-%m-%d"),
                "horarios": horarios
            })

    return resultado
