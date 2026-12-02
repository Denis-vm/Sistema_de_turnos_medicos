
from backend.db import ejecutar_consulta


def obtener_todos() -> list[dict]:
    query = """
        SELECT id, numero, piso
        FROM consultorios
        ORDER BY numero ASC
    """

    resultado = ejecutar_consulta(query)

    return resultado if resultado is not None else []


def obtener_por_id(id_consultorio: int) -> dict:
    query = """
        SELECT id, numero, piso
        FROM consultorios
        WHERE id = %s
    """

    resultado = ejecutar_consulta(query, (id_consultorio,))

    return resultado[0] if resultado else None


def obtener_por_numero(numero: int) -> dict:
    query = """
        SELECT id, numero, piso
        FROM consultorios
        WHERE numero = %s
    """

    resultado = ejecutar_consulta(query, (numero,))

    return resultado[0] if resultado else None


def crear(numero: int, piso: int) -> int | None:
    query = """
        INSERT INTO consultorios (numero, piso)
        VALUES (%s, %s)
    """

    return ejecutar_consulta(
        query,
        (numero, piso),
        modificar=True
    )


def contar_turnos_asociados(id_consultorio: int) -> int:
    query = """
        SELECT COUNT(*) AS total
        FROM turnos
        WHERE id_consultorio = %s
    """

    resultado = ejecutar_consulta(
        query,
        (id_consultorio,),
        obtener_uno=True
    )

    return resultado["total"] if resultado else 0


def contar_agendas_asociadas(id_consultorio: int) -> int:
    query = """
        SELECT COUNT(*) AS total
        FROM agendas
        WHERE id_consultorio = %s
    """

    resultado = ejecutar_consulta(
        query,
        (id_consultorio,),
        obtener_uno=True
    )

    return resultado["total"] if resultado else 0


def eliminar(id_consultorio: int) -> int | None:
    query = """
        DELETE FROM consultorios
        WHERE id = %s
    """

    return ejecutar_consulta(
        query,
        (id_consultorio,),
        modificar=True
    )


def actualizar(id_consultorio: int, numero: int, piso: int) -> int | None:
    query = """
        UPDATE consultorios
        SET numero = %s, piso = %s
        WHERE id = %s
    """

    return ejecutar_consulta(
        query,
        (numero, piso, id_consultorio),
        modificar=True
    )