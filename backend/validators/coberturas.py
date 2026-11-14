def validar_cobertura(datos, es_actualizacion=False):

    if not isinstance(datos, dict):
        return False, "El cuerpo de la solicitud debe ser un objeto JSON"

    if not datos:
        return False, "Debe enviar al menos un dato"

    campos_permitidos = {
        "nombre",
        "descripcion",
        "activa"
    }

    campos_invalidos = set(datos.keys()) - campos_permitidos

    if campos_invalidos:
        return False, f"Campos no permitidos: {', '.join(campos_invalidos)}"

    if not es_actualizacion and "nombre" not in datos:
        return False, "El nombre de la cobertura es obligatorio"

    if "nombre" in datos:
        if not isinstance(datos["nombre"], str) or not datos["nombre"].strip():
            return False, "El nombre debe ser un texto y no puede estar vacío"

    if "descripcion" in datos:
        if datos["descripcion"] is not None and not isinstance(datos["descripcion"], str):
            return False, "La descripción debe ser un texto"

    if "activa" in datos and type(datos["activa"]) is not bool:
        return False, "El campo activa debe ser verdadero o falso"

    return True, None
