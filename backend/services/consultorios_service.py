from backend.db import get_connection

import backend.repositories.consultorios_repository as consultorios_repo

# OBTENER TODOS LOS CONSULTORIOS
def obtener_todos_los_consultorios():
    return consultorios_repo.obtener_todos()


# OBTENER CONSULTORIO POR ID
def obtener_consultorio_por_id(id_consultorio):
    return consultorios_repo.obtener_por_id(id_consultorio)

# CREAR CONSULTORIO
def crear_consultorio(numero, piso):
    existente = consultorios_repo.obtener_por_numero(numero)
    if existente:
        raise ValueError(f"Ya existe un consultorio con el número {numero}")
    
    nuevo_id = consultorios_repo.crear(numero, piso)
    if not nuevo_id:
        print(nuevo_id)
        raise RuntimeError("No se pudo crear el consultorio en la base de datos")

    return nuevo_id

# MODIFICAR CONSULTORIO
def modificar_consultorio(id_consultorio, numero, piso):
    actual = consultorios_repo.obtener_por_id(id_consultorio)
    if not actual:
        raise LookupError("El consultorio no existe.")

    otro = consultorios_repo.obtener_por_numero(numero)
    if otro and otro["id"] != id_consultorio:
        raise ValueError(f"Ya existe otro consultorio con el número {numero}")

    filas = consultorios_repo.actualizar(id_consultorio, numero, piso)
    if filas is None:
        raise RuntimeError("No se pudo modificar el consultorio en la base de datos")

    return True

# ELIMINAR CONSULTORIO
def eliminar_consultorio(id_consultorio):
    actual = consultorios_repo.obtener_por_id(id_consultorio)
    if not actual:
        raise LookupError("El consultorio no existe.")

    if consultorios_repo.contar_turnos_asociados(id_consultorio) > 0:
        raise ValueError("No se puede eliminar el consultorio porque tiene turnos asociados.")

    if consultorios_repo.contar_agendas_asociadas(id_consultorio) > 0:
        raise ValueError("No se puede eliminar el consultorio porque tiene agendas asociadas.")

    filas = consultorios_repo.eliminar(id_consultorio)
    if not filas:
        raise RuntimeError("No se pudo eliminar el consultorio en la base de datos.")

    return True