
from backend.repositories import medicos_repository


# GET /medicos
def listar_medicos():
    return medicos_repository.listar_medicos()


# GET /medicos/{id}
def obtener_medico_por_id(id_medico):
    return medicos_repository.obtener_medico_por_id(id_medico)


# GET /medicos/especialidad/{id_especialidad}
def listar_medicos_por_especialidad(id_especialidad):
    return medicos_repository.listar_medicos_por_especialidad(id_especialidad)


# GET /medicos/{id}/agenda
def obtener_agenda_medico(id_medico):
    return medicos_repository.obtener_agenda_medico(id_medico)


# POST /medicos
def crear_medico(datos):

    campos = ["matricula", "nombre", "apellido", "id_especialidades"]

    # Comprobar que estén todos los campos
    for campo in campos:
        if campo not in datos or datos[campo] in (None, ""):
            return None, f"Falta el campo {campo}"

    # Validar los datos de texto
    for campo in ["matricula", "nombre", "apellido"]:
        if not isinstance(datos[campo], str) or not datos[campo].strip():
            return None, f"Valor inválido para {campo}"

    # Validar el ID de especialidad
    if type(datos["id_especialidades"]) is not int or datos["id_especialidades"] < 1:
        return None, "El ID de especialidad debe ser un entero positivo"

    # Comprobar que la matrícula no esté registrada
    medico_existente = medicos_repository.buscar_medico_por_matricula(
        datos["matricula"]
    )

    if medico_existente is not None:
        return None, "La matrícula ya está registrada"

    # Comprobar que la especialidad exista
    especialidad = medicos_repository.buscar_especialidad_por_id(
        datos["id_especialidades"]
    )

    if especialidad is None:
        return None, "La especialidad no existe"

    # Si se cumplen todas las reglas, crear el médico
    id_nuevo = medicos_repository.crear_medico(
        datos["matricula"],
        datos["nombre"],
        datos["apellido"],
        datos["id_especialidades"]
    )

    return id_nuevo, None



# PATCH /medicos/{id}
def modificar_medico(id_medico, datos):

    # Comprobar que el médico exista
    if obtener_medico_por_id(id_medico) is None:
        return None, "Médico no encontrado", "no_encontrado"

    campos = ["matricula", "nombre", "apellido", "id_especialidades"]

    # Comprobar que los campos estén permitidos
    for campo in datos:
        if campo not in campos:
            return None, f"Campo no permitido: {campo}", "validacion"

    # Validar los datos de texto
    for campo in ["matricula", "nombre", "apellido"]:
        if campo in datos:
            if not isinstance(datos[campo], str) or not datos[campo].strip():
                return None, f"Valor inválido para {campo}", "validacion"

    # Validar el ID de especialidad
    if "id_especialidades" in datos:
        id_esp = datos["id_especialidades"]

        if type(id_esp) is not int or id_esp < 1:
            return None, "Especialidad inválida", "validacion"

        especialidad = medicos_repository.buscar_especialidad_por_id(id_esp)

        if especialidad is None:
            return None, "La especialidad no existe", "validacion"

    # Comprobar que la matrícula no pertenezca a otro médico
    if "matricula" in datos:
        medico_existente = medicos_repository.buscar_medico_por_matricula(
            datos["matricula"]
        )

        if medico_existente is not None:
            if medico_existente["id"] != id_medico:
                return None, "La matrícula ya está registrada", "conflicto"

    # Si todo es válido, actualizar el médico
    resultado = medicos_repository.modificar_medico(id_medico, datos)

    if resultado is None:
        return None, "No se pudo actualizar el médico", "error_bd"

    return resultado, None, None



# DELETE /medicos/{id}
def eliminar_medico(id_medico):

    # Comprobar que el médico exista y esté activo
    if obtener_medico_por_id(id_medico) is None:
        return None, "Médico no encontrado", "no_encontrado"

    # Solicitar al repository que lo desactive
    resultado = medicos_repository.desactivar_medico(id_medico)

    if resultado is None or resultado == 0:
        return None, "No se pudo desactivar el médico", "error_bd"

    return resultado, None, None
