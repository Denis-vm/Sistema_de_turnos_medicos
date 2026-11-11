
from backend.db import get_connection
from werkzeug.security import generate_password_hash


def listar_usuarios():
    conexion = get_connection()
    cursor = conexion.cursor(dictionary=True)

    consulta = """
        SELECT id, nombre, apellido, email, rol, activo
        FROM usuarios
        WHERE activo = 1
    """

    cursor.execute(consulta)
    usuarios = cursor.fetchall()

    cursor.close()
    conexion.close()

    return usuarios


def obtener_usuario_por_id(id_usuario):
    conexion = get_connection()
    cursor = conexion.cursor(dictionary=True)

    consulta = """
        SELECT id, nombre, apellido, email, rol, activo
        FROM usuarios
        WHERE id = %s AND activo = 1
    """

    cursor.execute(consulta, (id_usuario,))
    usuario = cursor.fetchone()

    cursor.close()
    conexion.close()

    return usuario


def crear_usuario(nombre, apellido, email, password, rol):
    conexion = get_connection()
    cursor = conexion.cursor()

    password_hash = generate_password_hash(password)

    consulta = """
        INSERT INTO usuarios
        (nombre, apellido, email, password_hash, rol)
        VALUES (%s, %s, %s, %s, %s)
    """

    datos = (nombre, apellido, email, password_hash, rol)

    cursor.execute(consulta, datos)
    conexion.commit()

    id_nuevo = cursor.lastrowid

    cursor.close()
    conexion.close()

    return id_nuevo


def existe_email(email):
    conexion = get_connection()
    cursor = conexion.cursor()

    consulta = "SELECT id FROM usuarios WHERE email = %s"

    cursor.execute(consulta, (email,))
    usuario = cursor.fetchone()

    cursor.close()
    conexion.close()

    return usuario is not None


def modificar_usuario(id_usuario, datos):
    campos = ["nombre", "apellido", "email", "rol"]
    cambios = []
    valores = []

    for campo in campos:
        if campo in datos:
            cambios.append(campo + " = %s")
            valores.append(datos[campo])

    consulta = "UPDATE usuarios SET " + ", ".join(cambios)
    consulta += " WHERE id = %s AND activo = 1"

    valores.append(id_usuario)

    conexion = get_connection()
    cursor = conexion.cursor()

    cursor.execute(consulta, valores)
    conexion.commit()

    cursor.close()
    conexion.close()
