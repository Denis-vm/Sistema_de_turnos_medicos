# VALIDAR CREACIÓN DE TURNO

def validar_nuevo_turno(data):

    if not data:
        return False, "No se recibieron datos."

    campos_obligatorios = [
        'fecha_hora',
        'id_paciente',
        'id_medico',
        'id_consultorio',
        'id_cobertura'
    ]

    for campo in campos_obligatorios:

        if campo not in data or data[campo] in (None, ''):
            return False, f"El campo '{campo}' es obligatorio."

    return True, None


# VALIDAR ESTADO

def validar_estado_turno(data):

    if not data:
        return False, "No se recibieron datos."

    if 'estado' not in data:
        return False, "El campo 'estado' es obligatorio."

    estados_validos = [
        'pendiente',
        'confirmado',
        'cancelado',
        'atendido'
    ]

    if data['estado'] not in estados_validos:
        return False, "El estado indicado no es válido."

    return True, None


# VALIDAR CÓDIGO DE CHECK-IN

def validar_codigo_checkin(data):

    if not data:
        return False, "No se recibieron datos."

    if 'codigo' not in data:
        return False, "El campo 'codigo' es obligatorio."

    if not data['codigo']:
        return False, "El código no puede estar vacío."

    return True, None
