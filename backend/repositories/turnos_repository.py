from backend.db import get_connection

# ACTUALIZAR AUTOMATICAMENTE LOS ESTADOS DE LOS TURNOS
def actualizar_estados_automaticos():
    conexion = get_connection()
    cursor = conexion.cursor()

    try:
        cursor.execute("""
            UPDATE turnos
            SET estado = 'ausente'
            WHERE estado = 'reservado'
              AND horario_codigo_recepcionado IS NULL
              AND fecha_hora <= DATE_SUB(NOW(), INTERVAL 15 MINUTE)
        """)

        cursor.execute("""
            UPDATE turnos
            SET estado = 'atendido'
            WHERE estado = 'confirmado'
              AND fecha_hora <= DATE_SUB(NOW(), INTERVAL 30 MINUTE)
        """)

        conexion.commit()

    except Exception:
        conexion.rollback()
        raise

    finally:
        cursor.close()
        conexion.close()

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

# Obtener los turnos de un médico
def obtener_turnos_por_medico(id_medico):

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
            WHERE id_medico = %s
            ORDER BY fecha_hora ASC
        """

        cursor.execute(query, (id_medico,))

        return cursor.fetchall()

    except Exception as e:
        raise RuntimeError(
            f"Error al consultar los turnos del médico: {str(e)}"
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
                t.id,
                t.fecha_hora,
                t.estado,
                t.codigo_enviado_mail,
                t.horario_codigo_recepcionado,
                t.modalidad_pago,
                t.importe,
                t.id_paciente,
                t.id_medico,
                m.nombre AS nombre_medico,
                m.apellido AS apellido_medico,
                e.nombre AS especialidad,
                t.id_consultorio,
                c.numero AS numero_consultorio,
                c.piso,
                t.id_cobertura
            FROM turnos t
            INNER JOIN medicos m
                ON m.id = t.id_medico
            INNER JOIN especialidades e
                ON e.id = m.id_especialidades
            INNER JOIN consultorios c
                ON c.id = t.id_consultorio
            WHERE t.id = %s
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


# Obtener los datos necesarios para enviar el correo del turno
# También permite reutilizar un cursor de una transacción existente.
def obtener_datos_correo_turno(id_turno, cursor=None):

    query = """
        SELECT
            t.id,
            t.fecha_hora,
            t.codigo_enviado_mail,
            p.nombre AS nombre_paciente,
            p.apellido AS apellido_paciente,
            p.email,
            m.nombre AS nombre_medico,
            m.apellido AS apellido_medico,
            e.nombre AS especialidad,
            c.numero AS numero_consultorio,
            c.piso
        FROM turnos t
        INNER JOIN pacientes p
            ON p.id = t.id_paciente
        INNER JOIN medicos m
            ON m.id = t.id_medico
        INNER JOIN especialidades e
            ON e.id = m.id_especialidades
        INNER JOIN consultorios c
            ON c.id = t.id_consultorio
        WHERE t.id = %s
    """

    # Si recibimos un cursor, usamos la conexión existente.
    if cursor is not None:
        cursor.execute(query, (id_turno,))
        return cursor.fetchone()

    # Si no recibimos cursor, abrimos una conexión propia.
    conn = None
    cursor_propio = None

    try:
        conn = get_connection()
        cursor_propio = conn.cursor(dictionary=True)

        cursor_propio.execute(query, (id_turno,))

        return cursor_propio.fetchone()

    except Exception as e:
        raise RuntimeError(
            f"Error al obtener los datos del correo: {str(e)}"
        )

    finally:
        if cursor_propio:
            cursor_propio.close()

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

# Guardar el token de gestión de un turno
def guardar_token_gestion(id_turno, token_hash, fecha_expiracion):

    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        query = """
            UPDATE turnos
            SET token_gestion_hash = %s,
                token_gestion_expira_en = %s
            WHERE id = %s
              AND estado = 'reservado'
        """

        cursor.execute(
            query,
            (token_hash, fecha_expiracion, id_turno)
        )

        if cursor.rowcount == 0:
            raise ValueError(
                "No se pudo generar el enlace de gestión del turno."
            )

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

# Buscar un turno por su código QR
def obtener_turno_por_codigo(codigo):

    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        query = """
            SELECT id
            FROM turnos
            WHERE codigo_enviado_mail = %s
            LIMIT 2
        """

        cursor.execute(query, (codigo,))

        return cursor.fetchall()

    except Exception as e:
        raise RuntimeError(
            f"Error al buscar turno por código: {str(e)}"
        )

    finally:
        if cursor:
            cursor.close()

        if conn and conn.is_connected():
            conn.close()


# ==========================================================
# CONSULTAS PARA CREAR UN TURNO DENTRO DE UNA TRANSACCION
# ==========================================================

# Obtener los datos de un medico utilizando el cursor existente
def obtener_medico_para_reserva(cursor, id_medico):

    query = """
        SELECT id, acepta_particular, activo
        FROM medicos
        WHERE id = %s
        FOR UPDATE
    """

    cursor.execute(query, (id_medico,))
    return cursor.fetchone()


# Comprobar si el medico acepta una cobertura
def verificar_cobertura_medico(cursor, id_medico, id_cobertura):

    query = """
        SELECT c.id
        FROM coberturas c
        INNER JOIN medico_cobertura mc
            ON mc.id_cobertura = c.id
        WHERE mc.id_medico = %s
          AND c.id = %s
          AND c.activa = 1
          AND c.aceptada_por_clinica = 1
        LIMIT 1
    """

    cursor.execute(query, (id_medico, id_cobertura))
    return cursor.fetchone()


# Comprobar si existe un consultorio
def verificar_consultorio_reserva(cursor, id_consultorio):

    query = """
        SELECT id
        FROM consultorios
        WHERE id = %s
    """

    cursor.execute(query, (id_consultorio,))
    return cursor.fetchone()


# Obtener las agendas del medico para el dia y consultorio
def obtener_agendas_para_reserva(
    cursor,
    id_medico,
    id_consultorio,
    dia_semana
):

    query = """
        SELECT id, duracion_turno, hora_inicio, hora_fin
        FROM agenda
        WHERE id_medico = %s
          AND id_consultorio = %s
          AND dia_semana = %s
        FOR UPDATE
    """

    cursor.execute(
        query,
        (id_medico, id_consultorio, dia_semana)
    )

    return cursor.fetchall()


# Buscar turnos que se superpongan con el horario solicitado
def buscar_turno_superpuesto(
    cursor,
    id_medico,
    id_consultorio,
    fecha_hora,
    duracion
):

    query = """
        SELECT t.id
        FROM turnos t
        INNER JOIN agenda a
            ON a.id_medico = t.id_medico
           AND a.id_consultorio = t.id_consultorio
           AND a.dia_semana = CASE DAYOFWEEK(t.fecha_hora)
                WHEN 1 THEN 'domingo'
                WHEN 2 THEN 'lunes'
                WHEN 3 THEN 'martes'
                WHEN 4 THEN 'miércoles'
                WHEN 5 THEN 'jueves'
                WHEN 6 THEN 'viernes'
                WHEN 7 THEN 'sábado'
           END
        WHERE (t.id_medico = %s OR t.id_consultorio = %s)
          AND t.estado IN (
              'reservado', 'confirmado', 'atendido', 'ausente'
          )
          AND t.fecha_hora < DATE_ADD(
              %s, INTERVAL %s MINUTE
          )
          AND DATE_ADD(
              t.fecha_hora, INTERVAL a.duracion_turno MINUTE
          ) > %s
        LIMIT 1
        FOR UPDATE
    """

    cursor.execute(
        query,
        (
            id_medico,
            id_consultorio,
            fecha_hora,
            duracion,
            fecha_hora
        )
    )

    return cursor.fetchone()


# Buscar un paciente por DNI dentro de la misma transaccion
def buscar_paciente_por_dni_reserva(cursor, dni):

    query = """
        SELECT id
        FROM pacientes
        WHERE dni = %s
        FOR UPDATE
    """

    cursor.execute(query, (dni,))
    return cursor.fetchone()


# Crear un paciente dentro de la misma transaccion
def crear_paciente_reserva(cursor, datos):

    query = """
        INSERT INTO pacientes (
            dni,
            nombre,
            apellido,
            email,
            fecha_nacimiento,
            telefono
        )
        VALUES (%s, %s, %s, %s, %s, %s)
    """

    cursor.execute(
        query,
        (
            datos["dni"],
            datos["nombre"],
            datos["apellido"],
            datos["email"],
            datos["fecha_nacimiento"],
            datos.get("telefono") or None
        )
    )

    return cursor.lastrowid


# Insertar el turno dentro de la misma transaccion
def insertar_turno_reserva(
    cursor,
    fecha_hora,
    codigo,
    modalidad_pago,
    id_paciente,
    id_medico,
    id_consultorio,
    id_cobertura
):

    query = """
        INSERT INTO turnos (
            fecha_hora,
            estado,
            codigo_enviado_mail,
            modalidad_pago,
            importe,
            id_paciente,
            id_medico,
            id_consultorio,
            id_cobertura
        )
        VALUES (
            %s, 'reservado', %s, %s, NULL, %s, %s, %s, %s
        )
    """

    cursor.execute(
        query,
        (
            fecha_hora,
            codigo,
            modalidad_pago,
            id_paciente,
            id_medico,
            id_consultorio,
            id_cobertura
        )
    )

    return cursor.lastrowid

# ==========================================================
# CONSULTAS PARA CHECK-IN DENTRO DE UNA TRANSACCION
# ==========================================================

# Obtener y bloquear un turno para realizar el check-in
def obtener_turno_para_checkin(cursor, id_turno):

    query = """
        SELECT codigo_enviado_mail, estado
        FROM turnos
        WHERE id = %s
        FOR UPDATE
    """

    cursor.execute(query, (id_turno,))
    return cursor.fetchone()


# Actualizar el turno cuando el paciente llega a recepción
def actualizar_checkin(cursor, id_turno):

    query = """
        UPDATE turnos
        SET horario_codigo_recepcionado = NOW(),
            estado = 'confirmado'
        WHERE id = %s
    """

    cursor.execute(query, (id_turno,))

# ==========================================================
# CONSULTAS PARA GESTIONAR TURNOS MEDIANTE TOKEN
# ==========================================================

# Buscar y bloquear un turno mediante el hash del token
def obtener_turno_por_token(cursor, token_hash):

    query = """
        SELECT
            id,
            estado,
            token_gestion_expira_en
        FROM turnos
        WHERE token_gestion_hash = %s
        FOR UPDATE
    """

    cursor.execute(query, (token_hash,))
    return cursor.fetchone()


# Cancelar un turno e invalidar su token de gestion
def cancelar_turno_por_token(cursor, id_turno):

    query = """
        UPDATE turnos
        SET estado = 'cancelado',
            token_gestion_hash = NULL,
            token_gestion_expira_en = NULL
        WHERE id = %s
    """

    cursor.execute(query, (id_turno,))

# ACTUALIZAR AUTOMATICAMENTE LOS ESTADOS DE LOS TURNOS
def actualizar_estados_automaticos():
    conexion = get_connection()
    cursor = conexion.cursor()

    try:
        cursor.execute("""
            UPDATE turnos
            SET estado = 'ausente'
            WHERE estado = 'reservado'
              AND horario_codigo_recepcionado IS NULL
              AND fecha_hora <= DATE_SUB(NOW(), INTERVAL 15 MINUTE)
        """)

        cursor.execute("""
            UPDATE turnos
            SET estado = 'atendido'
            WHERE estado = 'confirmado'
              AND fecha_hora <= DATE_SUB(NOW(), INTERVAL 30 MINUTE)
        """)

        conexion.commit()

    except Exception:
        conexion.rollback()
        raise

    finally:
        cursor.close()
        conexion.close()

