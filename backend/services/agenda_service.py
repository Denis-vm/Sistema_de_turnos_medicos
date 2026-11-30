from backend.db import get_connection
from datetime import datetime, date, timedelta
from backend.repositories import agenda_repository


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

    return (
        inicio.strftime("%H:%M:%S"),
        fin.strftime("%H:%M:%S"),
        None
    )


# LISTAR TODAS LAS AGENDAS
def listar_agendas():
    return agenda_repository.listar_agendas()


# OBTENER UNA AGENDA POR ID
def obtener_agenda_por_id(id_agenda):
    return agenda_repository.obtener_agenda_por_id(id_agenda)


# COMPROBAR SI EXISTE EL CONSULTORIO
def existe_consultorio(id_consultorio):
    return agenda_repository.existe_consultorio(id_consultorio)


# CREAR UNA AGENDA
def crear_agenda(
    dia_semana,
    hora_inicio,
    hora_fin,
    duracion_turno,
    id_medico,
    id_consultorio
):
    return agenda_repository.crear_agenda(
        dia_semana,
        hora_inicio,
        hora_fin,
        duracion_turno,
        id_medico,
        id_consultorio
    )


# MODIFICAR UNA AGENDA
def modificar_agenda(id_agenda, datos):
    return agenda_repository.modificar_agenda(id_agenda, datos)

# COMPROBAR SI EXISTEN SUPERPOSICIONES
def hay_superposicion(
    dia_semana,
    hora_inicio,
    hora_fin,
    id_medico,
    id_consultorio,
    id_excluir=None
):
    return agenda_repository.hay_superposicion(
        dia_semana,
        hora_inicio,
        hora_fin,
        id_medico,
        id_consultorio,
        id_excluir
    )

# OBTENER LOS HORARIOS DISPONIBLES DE UN MEDICO PARA UNA FECHA
def obtener_disponibilidad_medico(id_medico, fecha):

    conexion = get_connection()
    cursor = conexion.cursor(dictionary=True)

    try:
        dia_semana = DIAS_SEMANA[fecha.weekday()]

        agendas = agenda_repository.obtener_agendas_por_medico_dia(
            id_medico,
            dia_semana
        )

        turnos_ocupados = agenda_repository.obtener_turnos_ocupados_medico_fecha(
            id_medico,
            dia_semana,
            fecha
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
