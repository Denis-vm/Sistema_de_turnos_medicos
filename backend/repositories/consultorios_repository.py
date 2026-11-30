
from backend.db import get_connection


# OBTENER TODOS LOS CONSULTORIOS
def obtener_todos_los_consultorios():
    conexion = get_connection()
    cursor = conexion.cursor(dictionary=True)

    try:
        query = """
            SELECT id, numero, piso
            FROM consultorios
            ORDER BY numero ASC
        """
        cursor.execute(query)
        return cursor.fetchall()
    finally:
        cursor.close()
        conexion.close()


# OBTENER CONSULTORIO POR ID
def obtener_consultorio_por_id(id_consultorio):
    conexion = get_connection()
    cursor = conexion.cursor(dictionary=True)

    try:
        query = """
            SELECT id, numero, piso
            FROM consultorios
            WHERE id = %s
        """
        cursor.execute(query, (id_consultorio,))
        return cursor.fetchone()
    finally:
        cursor.close()
        conexion.close()


# CREAR CONSULTORIO
def crear_consultorio(numero, piso):
    conexion = get_connection()
    cursor = conexion.cursor()

    try:
        query = """
            INSERT INTO consultorios (numero, piso)
            VALUES (%s, %s)
        """
        cursor.execute(query, (numero, piso))
        conexion.commit()
        return cursor.lastrowid
    except Exception:
        conexion.rollback()
        raise
    finally:
        cursor.close()
        conexion.close()


# MODIFICAR CONSULTORIO
def modificar_consultorio(id_consultorio, numero, piso):
    conexion = get_connection()
    cursor = conexion.cursor()

    try:
        query = """
            UPDATE consultorios
            SET numero = %s, piso = %s
            WHERE id = %s
        """
        cursor.execute(query, (numero, piso, id_consultorio))

        if cursor.rowcount == 0:
            cursor.execute(
                "SELECT id FROM consultorios WHERE id = %s",
                (id_consultorio,)
            )
            if cursor.fetchone() is None:
                raise ValueError("El consultorio no existe.")

        conexion.commit()
        return True
    except Exception:
        conexion.rollback()
        raise
    finally:
        cursor.close()
        conexion.close()


# ELIMINAR CONSULTORIO
def eliminar_consultorio(id_consultorio):
    conexion = get_connection()
    cursor = conexion.cursor()

    try:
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

        conexion.commit()
        return True
    except Exception:
        conexion.rollback()
        raise
    finally:
        cursor.close()
        conexion.close()
