
from backend.db import get_connection

# OBTENER TODAS LAS ESPECIALIDADES

def obtener_todas_las_especialidades():
    """
    Obtiene todas las especialidades ordenadas alfabéticamente.
    """

    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        query = """
            SELECT id, nombre, descripcion
            FROM especialidades
            ORDER BY nombre ASC
        """

        cursor.execute(query)

        return cursor.fetchall()

    except Exception as e:
        raise RuntimeError(
            f"Error al consultar especialidades: {str(e)}"
        )

    finally:
        if cursor:
            cursor.close()

        if conn and conn.is_connected():
            conn.close()

# OBTENER UNA ESPECIALIDAD POR ID

def obtener_especialidad_por_id(id_especialidad):
    """
    Obtiene los datos de una especialidad específica por su ID.
    """

    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        query = """
            SELECT id, nombre, descripcion
            FROM especialidades
            WHERE id = %s
        """

        cursor.execute(query, (id_especialidad,))

        especialidad = cursor.fetchone()

        return especialidad

    except Exception as e:
        raise RuntimeError(
            f"Error al consultar especialidad: {str(e)}"
        )

    finally:
        if cursor:
            cursor.close()

        if conn and conn.is_connected():
            conn.close()

# CREAR UNA NUEVA ESPECIALIDAD

def crear_especialidad(nombre, descripcion=""):
    """
    Inserta una nueva especialidad.
    """

    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        query = """
            INSERT INTO especialidades (nombre, descripcion)
            VALUES (%s, %s)
        """

        cursor.execute(
            query,
            (nombre.strip(), descripcion.strip())
        )

        conn.commit()

        return cursor.lastrowid

    except Exception as e:
        if conn:
            conn.rollback()

        raise RuntimeError(
            f"Error al insertar especialidad: {str(e)}"
        )

    finally:
        if cursor:
            cursor.close()

        if conn and conn.is_connected():
            conn.close()


# MODIFICAR UNA ESPECIALIDAD

def modificar_especialidad(id_especialidad, nombre, descripcion):
    """
    Modifica el nombre y la descripción de una especialidad.
    """

    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        query = """
            UPDATE especialidades
            SET nombre = %s, descripcion = %s
            WHERE id = %s
        """

        cursor.execute(
            query,
            (nombre.strip(), descripcion.strip(), id_especialidad)
        )

        conn.commit()

        return cursor.rowcount > 0

    except Exception as e:
        if conn:
            conn.rollback()

        raise RuntimeError(
            f"Error al modificar especialidad: {str(e)}"
        )

    finally:
        if cursor:
            cursor.close()

        if conn and conn.is_connected():
            conn.close()


# ELIMINAR UNA ESPECIALIDAD

def eliminar_especialidad(id_especialidad):
    """
    Elimina una especialidad si no tiene médicos asociados.
    """

    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        # Verificar si existen médicos asociados.

        query = """
            SELECT COUNT(*)
            FROM medicos
            WHERE id_especialidad = %s
        """

        cursor.execute(query, (id_especialidad,))

        cantidad_medicos = cursor.fetchone()[0]

        if cantidad_medicos > 0:
            raise ValueError(
                "No se puede eliminar la especialidad "
                "porque tiene médicos asociados."
            )

        # Eliminar especialidad.

        query = """
            DELETE FROM especialidades
            WHERE id = %s
        """

        cursor.execute(query, (id_especialidad,))

        if cursor.rowcount == 0:
            raise ValueError("La especialidad no existe.")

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
