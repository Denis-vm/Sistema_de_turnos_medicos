
from backend.db import get_connection


# Obtener todos los turnos
def obtener_todos_los_turnos():

    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        query = """
            SELECT
                id,
                fecha_hora,
                estado,
                codigo_enviado_mail,
                horario_codigo_recepcionado,
                modalidad_pago,
                importe,
                id_paciente,
                id_medico,
                id_consultorio,
                id_cobertura
            FROM turnos
            ORDER BY fecha_hora ASC
        """

        cursor.execute(query)

        return cursor.fetchall()

    except Exception as e:
        raise RuntimeError(
            f"Error al consultar turnos: {str(e)}"
        )

    finally:
        if cursor:
            cursor.close()

        if conn and conn.is_connected():
            conn.close()


# Obtener un turno por ID
def obtener_turno_por_id(id_turno):

    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        query = """
            SELECT
                id,
                fecha_hora,
                estado,
                codigo_enviado_mail,
                horario_codigo_recepcionado,
                modalidad_pago,
                importe,
                id_paciente,
                id_medico,
                id_consultorio,
                id_cobertura
            FROM turnos
            WHERE id = %s
        """

        cursor.execute(query, (id_turno,))

        return cursor.fetchone()

    except Exception as e:
        raise RuntimeError(
            f"Error al consultar turno: {str(e)}"
        )

    finally:
        if cursor:
            cursor.close()

        if conn and conn.is_connected():
            conn.close()


# Crear un turno
def crear_turno(data):

    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        query = """
            INSERT INTO turnos (
                fecha_hora,
                estado,
                codigo_enviado_mail,
                horario_codigo_recepcionado,
                modalidad_pago,
                importe,
                id_paciente,
                id_medico,
                id_consultorio,
                id_cobertura
            )
            VALUES (
                %s, %s, %s, %s, %s,
                %s, %s, %s, %s, %s
            )
        """

        cursor.execute(
            query,
            (
                data["fecha_hora"],
                data.get("estado", "pendiente"),
                data.get("codigo_enviado_mail"),
                data.get("horario_codigo_recepcionado"),
                data.get("modalidad_pago"),
                data.get("importe"),
                data["id_paciente"],
                data["id_medico"],
                data["id_consultorio"],
                data["id_cobertura"]
            )
        )

        conn.commit()

        return cursor.lastrowid

    except Exception as e:

        if conn:
            conn.rollback()

        raise RuntimeError(
            f"Error al crear turno: {str(e)}"
        )

    finally:
        if cursor:
            cursor.close()

        if conn and conn.is_connected():
            conn.close()


# Cancelar un turno
def cancelar_turno(id_turno):

    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        query = """
            UPDATE turnos
            SET estado = 'cancelado'
            WHERE id = %s
        """

        cursor.execute(query, (id_turno,))

        if cursor.rowcount == 0:
            raise ValueError("El turno no existe.")

        conn.commit()

    except Exception:

        if conn:
            conn.rollback()

        raise

    finally:
        if cursor:
            cursor.close()

        if conn and conn.is_connected():
            conn.close()


# Cambiar el estado de un turno
def cambiar_estado_turno(id_turno, estado):

    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        query = """
            UPDATE turnos
            SET estado = %s
            WHERE id = %s
        """

        cursor.execute(query, (estado, id_turno))

        if cursor.rowcount == 0:
            raise ValueError("El turno no existe.")

        conn.commit()

    except Exception:
        if conn:
            conn.rollback()
        raise

    finally:
        if cursor:
            cursor.close()

        if conn and conn.is_connected():
            conn.close()


# Obtener los datos necesarios para el check-in
def obtener_datos_checkin(id_turno):

    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        query = """
            SELECT codigo_enviado_mail, estado
            FROM turnos
            WHERE id = %s
        """

        cursor.execute(query, (id_turno,))

        return cursor.fetchone()

    finally:
        if cursor:
            cursor.close()

        if conn and conn.is_connected():
            conn.close()


# Registrar el check-in de un turno
def registrar_checkin(id_turno):

    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        query = """
            UPDATE turnos
            SET horario_codigo_recepcionado = NOW(),
                estado = 'confirmado'
            WHERE id = %s
        """

        cursor.execute(query, (id_turno,))
        conn.commit()

    except Exception:
        if conn:
            conn.rollback()
        raise

    finally:
        if cursor:
            cursor.close()

        if conn and conn.is_connected():
            conn.close()
