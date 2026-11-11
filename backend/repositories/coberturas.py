from backend.db import ejecutar_consulta


def listar_coberturas():
    sql = """
        SELECT id, nombre, descripcion, activa
        FROM coberturas
        WHERE activa = 1
        ORDER BY nombre ASC
    """

    return ejecutar_consulta(sql)


def obtener_cobertura_por_id(id):
    sql = """
        SELECT id, nombre, descripcion, activa
        FROM coberturas
        WHERE id = %s
    """

    return ejecutar_consulta(sql, (id,), obtener_uno=True)


def crear_cobertura(datos):
    sql = """
        INSERT INTO coberturas
        (nombre, descripcion, activa)
        VALUES (%s, %s, %s)
    """

    parametros = (
        datos["nombre"],
        datos.get("descripcion"),
        datos.get("activa", True)
    )

    return ejecutar_consulta(sql, parametros, modificar=True)


def actualizar_cobertura(id, datos):
    campos_permitidos = [
        "nombre",
        "descripcion",
        "activa"
    ]

    campos = [
        campo for campo in campos_permitidos
        if campo in datos
    ]

    if not campos:
        return 0

    asignaciones = ", ".join(
        f"{campo} = %s" for campo in campos
    )

    sql = f"""
        UPDATE coberturas
        SET {asignaciones}
        WHERE id = %s
    """

    parametros = tuple(datos[campo] for campo in campos) + (id,)

    return ejecutar_consulta(sql, parametros, modificar=True)


def eliminar_cobertura(id):
    sql = """
        UPDATE coberturas
        SET activa = 0
        WHERE id = %s AND activa = 1
    """

    return ejecutar_consulta(sql, (id,), modificar=True)
