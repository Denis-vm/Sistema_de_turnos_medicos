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