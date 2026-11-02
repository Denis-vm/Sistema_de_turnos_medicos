
def validar_nueva_especialidad(data):
    """
    valida los datos requeridos para crear o editar una especialidad.
    """

    if not data or not isinstance(data, dict):
        return False, "El cuerpo de la petición debe ser un objeto JSON válido"

    nombre = data.get('nombre')

    if not nombre or not isinstance(nombre, str) or len(nombre.strip()) == 0:
        return False, "El campo 'nombre' es obligatorio y debe ser un texto no vacío"

    if len(nombre) > 100:
        return False, "El nombre de la especialidad no puede superar los 100 caracteres"

    return True, None



def validar_modificacion_especialidad(data):
    """
    valida los datos enviados para modificar parcialmente
    una especialidad (PATCH).
    """

    # verificar que el cuerpo sea un objeto json valido
    if not data or not isinstance(data, dict):
        return False, "El cuerpo de la petición debe ser un objeto JSON válido"

    nombre = data.get('nombre')
    descripcion = data.get('descripcion')

    # verificar que al menos se envíe un campo para actualizar.
    if nombre is None and descripcion is None:
        return False, (
            "Debe enviar al menos un campo "
            "('nombre' o 'descripcion') para actualizar"
        )

    # validar el nombre si fue enviado
    if nombre is not None:

        if not isinstance(nombre, str) or len(nombre.strip()) == 0:
            return False, "El campo 'nombre' debe ser un texto no vacío"

        if len(nombre.strip()) > 100:
            return False, "El nombre de la especialidad no puede superar los 100 caracteres"

    # validar la descripción si fue enviada
    if descripcion is not None:

        if not isinstance(descripcion, str):
            return False, "El campo 'descripcion' debe ser una cadena de texto"

    return True, None
