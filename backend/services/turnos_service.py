from backend.db import get_connection


# OBTENER TODOS LOS TURNOS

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


# OBTENER UN TURNO POR ID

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


# CREAR UN TURNO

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
                data['fecha_hora'],
                data.get('estado', 'pendiente'),
                data.get('codigo_enviado_mail'),
                data.get('horario_codigo_recepcionado'),
                data.get('modalidad_pago'),
                data.get('importe'),
                data['id_paciente'],
                data['id_medico'],
                data['id_consultorio'],
                data['id_cobertura']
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


# CANCELAR UN TURNO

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


# CAMBIAR ESTADO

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

        cursor.execute(
            query,
            (estado, id_turno)
        )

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


# CHECK-IN MEDIANTE CÓDIGO

def realizar_checkin(id_turno, codigo):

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

        turno = cursor.fetchone()

        if not turno:
            raise ValueError("El turno no existe.")

        if turno['codigo_enviado_mail'] != codigo:
            raise ValueError("El código ingresado es incorrecto.")

        update_query = """
            UPDATE turnos
            SET horario_codigo_recepcionado = NOW(),
                estado = 'confirmado'
            WHERE id = %s
        """

        cursor.execute(update_query, (id_turno,))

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
