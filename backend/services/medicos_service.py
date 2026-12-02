from backend.repositories import medicos_repository
from datetime import datetime, date


# GET /medicos
def listar_medicos():
    return medicos_repository.listar_medicos()


# GET /medicos/{id}
def obtener_medico_por_id(id_medico):
    return medicos_repository.obtener_medico_por_id(id_medico)


# GET /medicos/especialidad/{id_especialidad}
def listar_medicos_por_especialidad(
    id_especialidad,
    id_cobertura=None,
    particular=False
):
    return medicos_repository.listar_medicos_por_especialidad(
        id_especialidad,
        id_cobertura=id_cobertura,
        particular=particular
    )


# GET /medicos/{id}/agenda
def obtener_agenda_medico(id_medico):
    return medicos_repository.obtener_agenda_medico(id_medico)


# POST /medicos
def crear_medico(datos):

    campos = [
        "matricula", "nombre", "apellido",
        "id_especialidades", "dni", "fecha_nacimiento"
    ]

    # Comprobar campos obligatorios
    for campo in campos:
        if campo not in datos or datos[campo] in (None, ""):
            return None, f"Falta el campo {campo}"

    # Validar datos de texto
    for campo in ["matricula", "nombre", "apellido", "dni"]:
        if not isinstance(datos[campo], str) or not datos[campo].strip():
            return None, f"Valor inválido para {campo}"

    # Preparar los datos
    matricula = datos["matricula"].strip()
    nombre = datos["nombre"].strip()
    apellido = datos["apellido"].strip()
    dni = datos["dni"].strip()

    # Validar DNI
    if not dni.isdigit():
        return None, "El DNI debe contener solo números"

    # Validar especialidad
    id_especialidad = datos["id_especialidades"]

    if type(id_especialidad) is not int or id_especialidad < 1:
        return None, "El ID de especialidad debe ser un entero positivo"

    # Validar fecha de nacimiento
    fecha = datos["fecha_nacimiento"]

    if not isinstance(fecha, str):
        return None, "Fecha de nacimiento inválida"

    try:
        fecha_validada = datetime.strptime(fecha, "%Y-%m-%d").date()
    except ValueError:
        return None, "La fecha debe tener formato AAAA-MM-DD"

    if fecha_validada > date.today():
        return None, "La fecha de nacimiento no puede ser futura"

    # Datos opcionales
    email = datos.get("email") or None
    telefono = datos.get("telefono") or None

    if email is not None:
        if not isinstance(email, str):
            return None, "Correo electrónico inválido"
        email = email.strip() or None

    if telefono is not None:
        if not isinstance(telefono, str):
            return None, "Teléfono inválido"
        telefono = telefono.strip() or None

    # Comprobar matrícula duplicada
    medico_existente = medicos_repository.buscar_medico_por_matricula(
        matricula
    )

    if medico_existente is not None:
        return None, "La matrícula ya está registrada"

    # Comprobar DNI duplicado
    medico_existente = medicos_repository.buscar_medico_por_dni(dni)

    if medico_existente is not None:
        return None, "El DNI ya está registrado"

    # Comprobar especialidad
    especialidad = medicos_repository.buscar_especialidad_por_id(
        id_especialidad
    )

    if especialidad is None:
        return None, "La especialidad no existe"

    # Crear médico
    id_nuevo = medicos_repository.crear_medico(
        matricula,
        nombre,
        apellido,
        id_especialidad,
        dni,
        fecha,
        email,
        telefono
    )

    if id_nuevo is None:
        return None, "No se pudo registrar el médico"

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

    # Actualizar el médico
    resultado = medicos_repository.modificar_medico(id_medico, datos)

    if resultado is None:
        return None, "No se pudo actualizar el médico", "error_bd"

    return resultado, None, None


# DELETE /medicos/{id}
def eliminar_medico(id_medico):

    # Comprobar que el médico exista y esté activo
    if obtener_medico_por_id(id_medico) is None:
        return None, "Médico no encontrado", "no_encontrado"

    # Desactivar médico
    resultado = medicos_repository.desactivar_medico(id_medico)

    if resultado is None or resultado == 0:
        return None, "No se pudo desactivar el médico", "error_bd"

    return resultado, None, None
