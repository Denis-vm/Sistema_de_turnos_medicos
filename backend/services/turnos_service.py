
from backend.repositories import turnos_repository


# OBTENER TODOS LOS TURNOS
def obtener_todos_los_turnos():
    return turnos_repository.obtener_todos_los_turnos()


# OBTENER UN TURNO POR ID
def obtener_turno_por_id(id_turno):
    return turnos_repository.obtener_turno_por_id(id_turno)


# Crear un turno
def crear_turno(data):
    return turnos_repository.crear_turno(data)


# Cancelar un turno
def cancelar_turno(id_turno):
    return turnos_repository.cancelar_turno(id_turno)


# Cambiar el estado de un turno
def cambiar_estado_turno(id_turno, estado):
    return turnos_repository.cambiar_estado_turno(id_turno, estado)


# Check-in mediante codigo
def realizar_checkin(id_turno, codigo):

    # Obtener los datos del turno
    turno = turnos_repository.obtener_datos_checkin(id_turno)

    # Comprobar que exista
    if turno is None:
        raise ValueError("El turno no existe.")

    # Comprobar que el codigo sea correcto
    if turno["codigo_enviado_mail"] != codigo:
        raise ValueError("El código ingresado es incorrecto.")

    # Registrar el ingreso del paciente
    turnos_repository.registrar_checkin(id_turno)
