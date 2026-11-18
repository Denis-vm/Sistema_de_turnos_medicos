
from backend.repositories import agenda_repository
from datetime import datetime

# GET /agenda
def listar_agendas():
    return agenda_repository.listar_agendas()


# GET /agenda/{id}
def obtener_agenda_por_id(id_agenda):
    return agenda_repository.obtener_agenda_por_id(id_agenda)


# Comprobar si existe un consultorio
def existe_consultorio(id_consultorio):
    return agenda_repository.existe_consultorio(id_consultorio)


# POST /agenda
def crear_agenda(dia_semana, hora_inicio, hora_fin,
                 duracion_turno, id_medico, id_consultorio):

    return agenda_repository.crear_agenda(
        dia_semana, hora_inicio, hora_fin,
        duracion_turno, id_medico, id_consultorio
    )


# Comprobar superposicion de horarios
def hay_superposicion(dia_semana, hora_inicio, hora_fin,
                      id_medico, id_consultorio, id_excluir=None):

    return agenda_repository.hay_superposicion(
        dia_semana, hora_inicio, hora_fin,
        id_medico, id_consultorio, id_excluir
    )


# PATCH /agenda/{id}
def modificar_agenda(id_agenda, datos):
    return agenda_repository.modificar_agenda(id_agenda, datos)


# Validar que el dia de la semana sea correcto
def validar_dia_semana(dia_semana):

    dias_validos = [
        "Lunes", "Martes", "Miercoles",
        "Jueves", "Viernes", "Sabado", "Domingo"
    ]

    return dia_semana in dias_validos


# Validar y preparar los horarios de una agenda
def validar_horarios(hora_inicio, hora_fin):

    try:
        inicio = datetime.strptime(hora_inicio, "%H:%M")
        fin = datetime.strptime(hora_fin, "%H:%M")

    except (ValueError, TypeError):
        return None, None, "Horario inválido. Usar HH:MM"

    if inicio >= fin:
        return None, None, "La hora de inicio debe ser anterior a la de fin"

    hora_inicio = inicio.strftime("%H:%M:%S")
    hora_fin = fin.strftime("%H:%M:%S")

    return hora_inicio, hora_fin, None
