from backend.db import obtener_conexion

#Lista de pacientes
def listar_pacientes():
    conexion = obtener_conexion()

    if conexion is None:
        return None
    try:
        cursor = conexion.cursor(dictionary=True)
        sql = """
        SELECT id, dni, nombre, apellido, email, fecha_nacimiento, telefono
        FROM pacientes  
        """
        cursor.execute(sql)
        pacientes = cursor.fetchall()
        return pacientes
    except Exception as error:
        print(f"Error al listar pacientes: {error}")
        return None
    finally:
        if cursor:
            cursor.close()
        if conexion:
            conexion.close()

#Buscar paciente por ID
def buscar_paciente_por_id(paciente_id):
    conexion = obtener_conexion()

    if conexion is None:
        return None
    try:
        cursor = conexion.cursor(dictionary=True)
        sql = """
        SELECT id, dni, nombre, apellido, email, fecha_nacimiento, telefono
        FROM pacientes
        WHERE id = %s
        """
        cursor.execute(sql, (paciente_id,))
        paciente = cursor.fetchone()
        return paciente
    except Exception as error:
        print(f"Error al buscar paciente por ID: {error}")
        return None
    finally:
        if cursor:
            cursor.close()
        if conexion:
            conexion.close()

#Buscar paciente por DNI
def buscar_paciente_por_dni(dni):
    conexion = obtener_conexion()

    if conexion is None:
        return None
    try:
        with conexion.cursor(dictionary=True) as cursor:
            sql = """
            SELECT id, dni, nombre, apellido, email, fecha_nacimiento, telefono
            FROM pacientes
            WHERE dni = %s
            """
            cursor.execute(sql, (dni,))
            paciente = cursor.fetchone()
            return paciente
    except Exception as error:
        print(f"Error al buscar paciente por DNI: {error}")
        return None
    finally:
        conexion.close()

#Crear paciente
def crear_paciente(dni, nombre, apellido, email, fecha_nacimiento, telefono):
    conexion = obtener_conexion()

    if conexion is None:
        return None
    try:
        with conexion.cursor() as cursor:
            sql = """
            INSERT INTO pacientes (dni, nombre, apellido, email, fecha_nacimiento, telefono)
            VALUES (%s, %s, %s, %s, %s, %s)
            """
            cursor.execute(sql, (dni, nombre, apellido, email, fecha_nacimiento, telefono))
            conexion.commit()
            return cursor.lastrowid
    except Exception as error:
        print(f"Error al crear paciente: {error}")
        return None
    finally:
        conexion.close()

#Actualizar paciente
def actualizar_paciente(paciente_id, dni, nombre, apellido, email, fecha_nacimiento, telefono):
    conexion = obtener_conexion()

    if conexion is None:
        return None
    try:
        with conexion.cursor() as cursor:
            sql = """
            UPDATE pacientes
            SET dni = %s, nombre = %s, apellido = %s, email = %s, fecha_nacimiento = %s, telefono = %s
            WHERE id = %s
            """
            cursor.execute(sql, (dni, nombre, apellido, email, fecha_nacimiento, telefono, paciente_id))
            conexion.commit()
            return cursor.rowcount # Retorna el número de filas actualizadas
    except Exception as error:
        print(f"Error al actualizar paciente: {error}")
        return None
    finally:
        conexion.close()

#eliminar paciente
def eliminar_paciente(paciente_id):
    conexion = obtener_conexion()

    if conexion is None:
        return None
    try:
        with conexion.cursor() as cursor:
            sql = "DELETE FROM pacientes WHERE id = %s"
            cursor.execute(sql, (paciente_id,))
            conexion.commit()
            return cursor.rowcount # Retorna el número de filas eliminadas
    except Exception as error:
        print(f"Error al eliminar paciente: {error}")
        return None
    finally:
        conexion.close()