from backend.repositories import consultorios_repository


# OBTENER TODOS LOS CONSULTORIOS
def obtener_todos_los_consultorios():
    return consultorios_repository.obtener_todos_los_consultorios()


# OBTENER CONSULTORIO POR ID
def obtener_consultorio_por_id(id_consultorio):
    return consultorios_repository.obtener_consultorio_por_id(
        id_consultorio
    )


# CREAR CONSULTORIO
def crear_consultorio(numero, piso):
    return consultorios_repository.crear_consultorio(numero, piso)


# MODIFICAR CONSULTORIO
def modificar_consultorio(id_consultorio, numero, piso):
    return consultorios_repository.modificar_consultorio(
        id_consultorio,
        numero,
        piso
    )


# ELIMINAR CONSULTORIO
def eliminar_consultorio(id_consultorio):
    return consultorios_repository.eliminar_consultorio(id_consultorio)
