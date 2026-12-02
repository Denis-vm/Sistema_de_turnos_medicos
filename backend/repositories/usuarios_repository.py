
from backend.db import ejecutar_consulta


# Obtener todos los usuarios activos
def listar_usuarios():
    sql = """
        SELECT id, nombre, apellido, email, rol, activo
        FROM usuarios
        WHERE activo = 1
    """

    return ejecutar_consulta(sql)


# Obtener un usuario por su ID
def obtener_usuario_por_id(id_usuario):
    sql = """
        SELECT id, nombre, apellido, email, rol, activo
        FROM usuarios
        WHERE id = %s AND activo = 1
    """

    return ejecutar_consulta(sql, (id_usuario,), obtener_uno=True)


# Crear un usuario en la base de datos
def crear_usuario(nombre, apellido, email, password_hash, rol):
    sql = """
        INSERT INTO usuarios
        (nombre, apellido, email, password_hash, rol)
        VALUES (%s, %s, %s, %s, %s)
    """

    datos = (nombre, apellido, email, password_hash, rol)

    return ejecutar_consulta(sql, datos, modificar=True)


# Buscar un usuario por su email
def buscar_usuario_por_email(email):
    sql = """
        SELECT id
        FROM usuarios
        WHERE email = %s
    """

    return ejecutar_consulta(sql, (email,), obtener_uno=True)


# Modificar los datos de un usuario
def modificar_usuario(id_usuario, datos):

    campos = ["nombre", "apellido", "email", "rol"]

    cambios = []
    valores = []

    for campo in campos:
        if campo in datos:
            cambios.append(campo + " = %s")
            valores.append(datos[campo])

    if not cambios:
        return 0

    sql = "UPDATE usuarios SET " + ", ".join(cambios)
    sql += " WHERE id = %s AND activo = 1"

    valores.append(id_usuario)

    return ejecutar_consulta(sql, valores, modificar=True)


# Buscar los datos de un usuario para iniciar sesión
def buscar_usuario_para_login(email):
    sql = """
        SELECT id, email, password_hash, rol, activo
        FROM usuarios
        WHERE email = %s
    """

    return ejecutar_consulta(sql, (email,), obtener_uno=True)
