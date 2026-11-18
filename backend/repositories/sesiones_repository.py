
from backend.db import ejecutar_consulta


# Registrar una nueva sesión
def registrar_sesion(id_sesion, id_usuario, expira_en):

    sql = """
        INSERT INTO sesiones_auth (id, id_usuario, expira_en)
        VALUES (%s, %s, %s)
    """

    datos = (id_sesion, id_usuario, expira_en)

    return ejecutar_consulta(sql, datos, modificar=True)


# Buscar una sesión por su ID
def buscar_sesion(id_sesion):

    sql = """
        SELECT id, id_usuario, revocada, expira_en
        FROM sesiones_auth
        WHERE id = %s
    """

    return ejecutar_consulta(sql, (id_sesion,), obtener_uno=True)


# Revocar una sesión al cerrar sesión
def revocar_sesion(id_sesion):

    sql = """
        UPDATE sesiones_auth
        SET revocada = 1
        WHERE id = %s AND revocada = 0
    """

    return ejecutar_consulta(sql, (id_sesion,), modificar=True)
