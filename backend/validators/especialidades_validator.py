
def validar_nueva_especialidad(data):
    """Valida los datos necesarios para crear una especialidad."""

    if not data or not isinstance(data, dict):
        return False, "el cuerpo de la peticion debe ser un objeto JSON valido"

    nombre = data.get("nombre")

    if not isinstance(nombre, str) or not nombre.strip():
        return False, "el campo 'nombre' es obligatorio y debe ser un texto no vacio"

    if len(nombre.strip()) > 100:
        return False, "el nombre de la especialidad no puede superar los 100 caracteres"

    return True, None


def validar_modificacion_especialidad(data):
    """valida los datos para modificar una especialidad"""

    if not data or not isinstance(data, dict):
        return False, "el cuerpo de la peticion debe ser un objeto JSON valido"

    nombre = data.get("nombre")
    descripcion = data.get("descripcion")

    if nombre is None and descripcion is None:
        return False, "debe enviar al menos un campo ('nombre' o 'descripcion') para actualizar"

    if nombre is not None:
        if not isinstance(nombre, str) or not nombre.strip():
            return False, "el campo 'nombre' debe ser un texto no vacio"

        if len(nombre.strip()) > 100:
            return False, "el nombre de la especialidad no puede superar los 100 caracteres"

    if descripcion is not None and not isinstance(descripcion, str):
        return False, "el campo 'descripcion' debe ser una cadena de texto"

    return True, None
