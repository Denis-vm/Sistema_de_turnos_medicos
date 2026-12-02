
from backend.db import ejecutar_consulta


def obtener_todas():
    """retorna la lista de todas las especialidades"""

    sql = """
        SELECT id, nombre, descripcion
        FROM especialidades
    """

    resultado = ejecutar_consulta(sql)

    return resultado if resultado is not None else []


def obtener_por_id(id_especialidad):
    """retorna una especialidad por id o none si no existe"""

    sql = """
        SELECT id, nombre, descripcion
        FROM especialidades
        WHERE id = %s
    """

    return ejecutar_consulta(
        sql,
        (id_especialidad,),
        obtener_uno=True
    )


def crear(nombre, descripcion=""):
    """inserta una nueva especialidad y retorna el id generado"""

    sql = """
        INSERT INTO especialidades (nombre, descripcion)
        VALUES (%s, %s)
    """

    return ejecutar_consulta(
        sql,
        (nombre, descripcion),
        modificar=True
    )


def modificar(id_especialidad, nombre, descripcion):
    """actualiza los datos de una especialidad existente"""

    sql = """
        UPDATE especialidades
        SET nombre = %s, descripcion = %s
        WHERE id = %s
    """

    return ejecutar_consulta(
        sql,
        (nombre, descripcion, id_especialidad),
        modificar=True
    )


def contar_medicos_asociados(id_especialidad):
    """cuenta cuantos medicos tienen asignada esta especialidad"""

    sql = """
        SELECT COUNT(*) AS total
        FROM medicos
        WHERE id_especialidades = %s
    """

    resultado = ejecutar_consulta(
        sql,
        (id_especialidad,),
        obtener_uno=True
    )

    return resultado["total"] if resultado else 0


def eliminar(id_especialidad):
    """elimina una especialidad por su id"""

    sql = """
        DELETE FROM especialidades
        WHERE id = %s
    """

    return ejecutar_consulta(
        sql,
        (id_especialidad,),
        modificar=True
    )
