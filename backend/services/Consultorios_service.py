
from backend.db import get_connection


# OBTENER TODOS LOS CONSULTORIOS
def obtener_todos_los_consultorios():
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        query = """
            SELECT id, numero, piso
            FROM consultorios
            ORDER BY numero ASC
        """

        cursor.execute(query)
        return cursor.fetchall()

    except Exception as e:
        raise RuntimeError(
            f"Error al consultar consultorios: {str(e)}"
        )
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


# OBTENER CONSULTORIO POR ID
def obtener_consultorio_por_id(id_consultorio):
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        query = """
            SELECT id, numero, piso
            FROM consultorios
            WHERE id = %s
        """

        cursor.execute(query, (id_consultorio,))
        return cursor.fetchone()

    except Exception as e:
        raise RuntimeError(
            f"Error al consultar consultorio: {str(e)}"
        )
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


# CREAR CONSULTORIO
def crear_consultorio(numero, piso):
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        query = """
            INSERT INTO consultorios (numero, piso)
            VALUES (%s, %s)
        """

        cursor.execute(query, (numero, piso))
        conn.commit()

        return cursor.lastrowid

    except Exception as e:
        if conn:
            conn.rollback()
        raise RuntimeError(
            f"Error al crear consultorio: {str(e)}"
        )
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


# MODIFICAR CONSULTORIO
def modificar_consultorio(id_consultorio, numero, piso):
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        query = """
            UPDATE consultorios
            SET numero = %s, piso = %s
            WHERE id = %s
        """

        cursor.execute(
            query, (numero, piso, id_consultorio)
        )

        if cursor.rowcount == 0:
            cursor.execute(
                "SELECT id FROM consultorios WHERE id = %s",
                (id_consultorio,)
            )
            if cursor.fetchone() is None:
                raise ValueError("El consultorio no existe.")

        conn.commit()
        return True

    except Exception:
        if conn:
            conn.rollback()
        raise
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


# ELIMINAR CONSULTORIO
def eliminar_consultorio(id_consultorio):
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        # Verificar si tiene turnos asociados
        cursor.execute(
            """
            SELECT COUNT(*)
            FROM turnos
            WHERE id_consultorio = %s
            """,
            (id_consultorio,)
        )

        cantidad_turnos = cursor.fetchone()[0]

        if cantidad_turnos > 0:
            raise ValueError(
                "No se puede eliminar el consultorio "
                "porque tiene turnos asociados."
            )

        # Verificar si tiene agendas asociadas
        cursor.execute(
            """
            SELECT COUNT(*)
            FROM agenda
            WHERE id_consultorio = %s
            """,
            (id_consultorio,)
        )

        cantidad_agendas = cursor.fetchone()[0]

        if cantidad_agendas > 0:
            raise ValueError(
                "No se puede eliminar el consultorio "
                "porque tiene agendas asociadas."
            )

        cursor.execute(
            "DELETE FROM consultorios WHERE id = %s",
            (id_consultorio,)
        )

        if cursor.rowcount == 0:
            raise ValueError("El consultorio no existe.")

        conn.commit()
        return True

    except Exception:
        if conn:
            conn.rollback()
        raise
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()
