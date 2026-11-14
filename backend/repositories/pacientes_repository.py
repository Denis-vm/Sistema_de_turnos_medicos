from backend.db import ejecutar_consulta

# Listar pacientes
def listar_pacientes():
    sql = """
        SELECT id, dni, nombre, apellido, email,
               fecha_nacimiento, telefono
        FROM pacientes
    """

    return ejecutar_consulta(sql)

# Buscar paciente por ID
def buscar_paciente_por_id(paciente_id):
    sql = """
        SELECT id, dni, nombre, apellido, email,
               fecha_nacimiento, telefono
        FROM pacientes
        WHERE id = %s
    """

    return ejecutar_consulta(sql, (paciente_id,), obtener_uno=True)


# Buscar paciente por DNI
def buscar_paciente_por_dni(dni):
    sql = """
        SELECT id, dni, nombre, apellido, email,
               fecha_nacimiento, telefono
        FROM pacientes
        WHERE dni = %s
    """

    return ejecutar_consulta(sql, (dni,), obtener_uno=True)


# Crear paciente
def crear_paciente(dni, nombre, apellido, email, fecha_nacimiento, telefono):
    sql = """
        INSERT INTO pacientes (dni, nombre, apellido, email, fecha_nacimiento, telefono)
        VALUES (%s, %s, %s, %s, %s, %s)
    """
    return ejecutar_consulta(sql, (dni, nombre, apellido, email, fecha_nacimiento, telefono), modificar=True)

#Acutulizar paciente
def actualizar_paciente(paciente_id, dni, nombre, apellido, email, fecha_nacimiento, telefono):
    sql = """
        UPDATE pacientes
        SET dni = %s, nombre = %s, apellido = %s, email = %s, fecha_nacimiento = %s, telefono = %s
        WHERE id = %s
    """
    return ejecutar_consulta(sql, (dni, nombre, apellido, email, fecha_nacimiento, telefono, paciente_id), modificar=True)

#eliminar paciente
def eliminar_paciente(paciente_id):
    sql = "DELETE FROM pacientes WHERE id = %s"
    return ejecutar_consulta(sql, (paciente_id,), modificar=True)

# Consultar coberturas de un paciente
def obtener_coberturas_paciente(paciente_id):
    sql = """
        SELECT DISTINCT c.id, c.nombre, c.descripcion,
                        c.activa, c.aceptada_por_clinica
        FROM coberturas c
        INNER JOIN turnos t ON t.id_cobertura = c.id
        WHERE t.id_paciente = %s
        ORDER BY c.nombre
    """
    return ejecutar_consulta(sql, (paciente_id,))
    