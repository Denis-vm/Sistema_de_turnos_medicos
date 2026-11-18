from backend.repositories.pacientes_repository import (
    listar_pacientes as listar_pacientes_repository,
    buscar_paciente_por_id as buscar_paciente_por_id_repository,
    buscar_paciente_por_dni as buscar_paciente_por_dni_repository,
    crear_paciente as crear_paciente_repository,
    actualizar_paciente as actualizar_paciente_repository,
    eliminar_paciente as eliminar_paciente_repository
)

# Listar pacientes
def listar_pacientes():
    return listar_pacientes_repository()

# Buscar paciente por ID
def buscar_paciente_por_id(paciente_id):
    return buscar_paciente_por_id_repository(paciente_id)

# Buscar paciente por DNI
def buscar_paciente_por_dni(dni):
    return buscar_paciente_por_dni_repository(dni)

# Crear paciente
def crear_paciente(dni, nombre, apellido, email, fecha_nacimiento, telefono):
    return crear_paciente_repository(
        dni, nombre, apellido, email, fecha_nacimiento, telefono
    )

# Actualizar paciente
def actualizar_paciente(paciente_id, dni, nombre, apellido, email, fecha_nacimiento, telefono):
    return actualizar_paciente_repository(
        paciente_id, dni, nombre, apellido, email, fecha_nacimiento, telefono
    )

# Eliminar paciente
def eliminar_paciente(paciente_id):
    return eliminar_paciente_repository(paciente_id)