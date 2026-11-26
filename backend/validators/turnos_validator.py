from backend.validators.pacientes import validar_datos_paciente

# VALIDAR CREACIÓN DE TURNO
def validar_nuevo_turno(data):

    if not isinstance(data, dict) or not data:
        return False, "No se recibieron datos válidos."

    campos_obligatorios = [
        'fecha_hora',
        'id_medico',
        'id_consultorio',
        'dni',
        'nombre',
        'apellido',
        'email',
        'fecha_nacimiento'
    ]

    for campo in campos_obligatorios:

        if campo not in data or data[campo] is None or str(data[campo]).strip() == '':
            return False, f"El campo '{campo}' es obligatorio."

    # La clave debe existir, aunque su valor puede ser None.
    # None significa que el paciente eligió atención particular.
    if 'id_cobertura' not in data:
        return False, "El campo 'id_cobertura' es obligatorio."

    return True, None


    # Validar los datos personales del paciente.
    error_paciente = validar_datos_paciente(data)

    if error_paciente:
        return False, error_paciente

# VALIDAR ESTADO
def validar_estado_turno(data):

    if not isinstance(data, dict) or not data:
        return False, "No se recibieron datos válidos."

    if 'estado' not in data:
        return False, "El campo 'estado' es obligatorio."

    estados_validos = [
        'reservado',
        'confirmado',
        'atendido',
        'cancelado',
        'ausente'
    ]

    if data['estado'] not in estados_validos:
        return False, "El estado indicado no es válido."

    return True, None


# VALIDAR CÓDIGO DE CHECK-IN
def validar_codigo_checkin(data):

    if not isinstance(data, dict) or not data:
        return False, "No se recibieron datos válidos."

    if 'codigo' not in data:
        return False, "El campo 'codigo' es obligatorio."

    if not isinstance(data['codigo'], str) or not data['codigo'].strip():
        return False, "El código no puede estar vacío."

    return True, None
