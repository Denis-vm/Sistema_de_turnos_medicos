# VALIDAR NUEVO CONSULTORIO
def validar_nuevo_consultorio(data):
    if not isinstance(data, dict) or not data:
        return False, "No se recibieron datos validos."

    campos_obligatorios = ['numero', 'piso']

    for campo in campos_obligatorios:
        if campo not in data or data[campo] is None:
            return False, f"El campo '{campo}' es obligatorio."

        if isinstance(data[campo], bool) or not isinstance(
            data[campo], int
        ):
            return False, f"El campo '{campo}' debe ser un numero entero."

    if data['numero'] <= 0:
        return False, "El numero del consultorio debe ser mayor a cero."

    if data['piso'] < 0:
        return False, "El piso no puede ser negativo."

    return True, None


# VALIDAR MODIFICACION
def validar_modificar_consultorio(data):
    return validar_nuevo_consultorio(data)
