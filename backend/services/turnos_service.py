import secrets
from datetime import datetime
from backend.db import get_connection
from backend.validators.pacientes import validar_datos_paciente
from backend.services.email_service import enviar_correo
from backend.services.qr_service import generar_qr


def crear_turno(data):
    
    # Validar los datos del paciente.
    error_validacion = validar_datos_paciente(data)

    if error_validacion:
        raise ValueError(error_validacion)

    
    conexion = get_connection()
    cursor = conexion.cursor(dictionary=True)

    try:
        # Iniciar una transacción.
        conexion.start_transaction()

        # Obtener y convertir los identificadores.
        id_medico = int(data['id_medico'])
        id_consultorio = int(data['id_consultorio'])

        # Normalizar la fecha y hora.
        fecha_hora = datetime.strptime(
            str(data['fecha_hora']).replace('T', ' '),
            '%Y-%m-%d %H:%M:%S'
        )

        # Obtener la cobertura.
        id_cobertura = data['id_cobertura']

        if id_cobertura is not None:
            id_cobertura = int(id_cobertura)

        # Determinar la modalidad de pago.
        if id_cobertura is not None:
            modalidad_pago = 'cobertura'
        else:
            modalidad_pago = 'particular'

        # Verificar que el médico exista y esté activo.
        sql_medico = """
            SELECT id, acepta_particular, activo
            FROM medicos
            WHERE id = %s
        """

        cursor.execute(sql_medico, (id_medico,))
        medico = cursor.fetchone()

        if not medico:
            raise ValueError('El médico seleccionado no existe.')

        if not medico['activo']:
            raise ValueError('El médico seleccionado no está activo.')


        # Verificar que el médico acepte la modalidad elegida.
        if id_cobertura is not None:

            sql_cobertura = """
                SELECT c.id
                FROM coberturas c
                INNER JOIN medico_cobertura mc
                    ON mc.id_cobertura = c.id
                WHERE mc.id_medico = %s
                  AND mc.id_cobertura = %s
                  AND c.activa = 1
            """

            cursor.execute(
                sql_cobertura,
                (id_medico, id_cobertura)
            )

            if not cursor.fetchone():
                raise ValueError(
                    'El médico no acepta la cobertura seleccionada '
                    'o la cobertura no está activa.'
                )

        else:

            if not medico['acepta_particular']:
                raise ValueError(
                    'El médico no acepta atención particular.'
                )
            
        # Verificar que el consultorio exista.
        sql_consultorio = """
            SELECT id
            FROM consultorios
            WHERE id = %s
        """

        cursor.execute(sql_consultorio, (id_consultorio,))

        if not cursor.fetchone():
            raise ValueError(
                'El consultorio seleccionado no existe.'
            )


        # Buscar y bloquear la agenda correspondiente.
        # FOR UPDATE evita que otra reserva modifique
        # simultáneamente esta misma agenda.
        sql_agenda = """
            SELECT id, duracion_turno
            FROM agenda
            WHERE id_medico = %s
              AND id_consultorio = %s
              AND fecha_hora_inicio <= %s
              AND DATE_ADD(
                    %s,
                    INTERVAL duracion_turno MINUTE
                  ) <= fecha_hora_fin
              AND MOD(
                    TIMESTAMPDIFF(
                        MINUTE,
                        fecha_hora_inicio,
                        %s
                    ),
                    duracion_turno
                  ) = 0
            LIMIT 1
            FOR UPDATE
        """

        cursor.execute(
            sql_agenda,
            (
                id_medico,
                id_consultorio,
                fecha_hora,
                fecha_hora,
                fecha_hora
            )
        )

        agenda = cursor.fetchone()

        if not agenda:
            raise ValueError(
                'El horario seleccionado no pertenece a una agenda disponible.'
            )

        duracion = agenda['duracion_turno']

        # Comprobar que no exista otro turno que se superponga.
        sql_turno_existente = """
            SELECT t.id
            FROM turnos t
            JOIN agenda a
              ON a.id_medico = t.id_medico
             AND a.id_consultorio = t.id_consultorio
             AND t.fecha_hora >= a.fecha_hora_inicio
             AND t.fecha_hora < a.fecha_hora_fin
            WHERE (t.id_medico = %s OR t.id_consultorio = %s)
              AND t.estado IN (
                  'reservado',
                  'confirmado',
                  'atendido',
                  'ausente'
              )
              AND t.fecha_hora < DATE_ADD(
                  %s,
                  INTERVAL %s MINUTE
              )
              AND DATE_ADD(
                  t.fecha_hora,
                  INTERVAL a.duracion_turno MINUTE
              ) > %s
            LIMIT 1
            FOR UPDATE
        """

        cursor.execute(
            sql_turno_existente,
            (
                id_medico,
                id_consultorio,
                fecha_hora,
                duracion,
                fecha_hora
            )
        )

        if cursor.fetchone():
            raise ValueError(
                'El horario seleccionado ya fue reservado.'
            )


        # Buscar al paciente por DNI.
        sql_paciente = """
            SELECT id
            FROM pacientes
            WHERE dni = %s
            FOR UPDATE
        """

        cursor.execute(sql_paciente, (data['dni'],))
        paciente = cursor.fetchone()

        if paciente:
            id_paciente = paciente['id']

        else:
            # Si no existe, registrar al paciente.
            sql_crear_paciente = """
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
                sql_crear_paciente,
                (
                    data['dni'],
                    data['nombre'],
                    data['apellido'],
                    data['email'],
                    data['fecha_nacimiento'],
                    data.get('telefono') or None
                )
            )

            id_paciente = cursor.lastrowid

        # Generar un código único de confirmación.
        codigo_confirmacion = secrets.token_hex(8)

        # Crear el turno.
        sql_crear_turno = """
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
            VALUES (%s, 'reservado', %s, %s, NULL, %s, %s, %s, %s)
        """
        cursor.execute(
            sql_crear_turno,
            (
                fecha_hora,
                codigo_confirmacion,
                modalidad_pago,
                id_paciente,
                id_medico,
                id_consultorio,
                id_cobertura
            )
        )

        id_turno = cursor.lastrowid

        # Confirmar todas las operaciones juntas.
        conexion.commit()

        return id_turno

    except Exception:
        # Si algo falla, revertir todas las operaciones.
        conexion.rollback()
        raise

    finally:
        cursor.close()
        conexion.close()


# OBTENER LOS DATOS DE UN TURNO PARA ENVIAR EL CORREO
def obtener_datos_correo_turno(id_turno):

    conexion = get_connection()
    cursor = conexion.cursor(dictionary=True)

    try:
        sql = """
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

        cursor.execute(sql, (id_turno,))

        return cursor.fetchone()

    finally:
        cursor.close()
        conexion.close()


# ENVIAR CORREO DE CONFIRMACIÓN DEL TURNO
def enviar_confirmacion_turno(id_turno):

    # Obtener los datos de la reserva.
    datos = obtener_datos_correo_turno(id_turno)

    if not datos:
        raise ValueError("No se encontraron los datos del turno.")

    # Obtener y formatear la fecha y hora.
    fecha_hora = datos['fecha_hora']

    fecha = fecha_hora.strftime('%d/%m/%Y')
    hora = fecha_hora.strftime('%H:%M')

    # Obtener el código de confirmación.
    codigo = datos['codigo_enviado_mail']

    # Generar la imagen QR.
    imagen_qr = generar_qr(codigo)

    # Preparar el asunto.
    asunto = "Confirmación de turno - Centro Médico Salud Integral"

    # Preparar el mensaje de texto.
    mensaje_texto = f"""
    Hola {datos['nombre_paciente']} {datos['apellido_paciente']},

    Tu turno médico fue reservado correctamente.

    DATOS DEL TURNO

    Médico: {datos['nombre_medico']} {datos['apellido_medico']}
    Especialidad: {datos['especialidad']}
    Fecha: {fecha}
    Hora: {hora}
    Consultorio: {datos['numero_consultorio']}
    Piso: {datos['piso']}

    CÓDIGO DE CONFIRMACIÓN

    {codigo}

    Adjuntamos el código QR que deberás presentar al llegar
    al centro médico para realizar el check-in en recepción.

    Saludos,
    Centro Médico Salud Integral
    """

    # Enviar el correo con el QR adjunto.
    enviar_correo(
        destinatario=datos['email'],
        asunto=asunto,
        mensaje_texto=mensaje_texto,
        archivo_adjunto=imagen_qr,
        nombre_adjunto="codigo_qr_turno.png"
    )

    return True


# OBTENER TODOS LOS TURNOS
def obtener_todos_los_turnos():

    conexion = get_connection()
    cursor = conexion.cursor(dictionary=True)

    try:
        sql = """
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

        cursor.execute(sql)
        return cursor.fetchall()

    finally:
        cursor.close()
        conexion.close()


# OBTENER UN TURNO POR ID
def obtener_turno_por_id(id_turno):

    conexion = get_connection()
    cursor = conexion.cursor(dictionary=True)

    try:
        sql = """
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

        cursor.execute(sql, (id_turno,))
        return cursor.fetchone()

    finally:
        cursor.close()
        conexion.close()


# CANCELAR UN TURNO
def cancelar_turno(id_turno):

    conexion = get_connection()
    cursor = conexion.cursor()

    try:
        sql = """
            UPDATE turnos
            SET estado = 'cancelado'
            WHERE id = %s
        """

        cursor.execute(sql, (id_turno,))

        if cursor.rowcount == 0:
            raise ValueError("El turno no existe.")

        conexion.commit()

    except Exception:
        conexion.rollback()
        raise

    finally:
        cursor.close()
        conexion.close()


# CAMBIAR ESTADO DEL TURNO
def cambiar_estado_turno(id_turno, estado):

    conexion = get_connection()
    cursor = conexion.cursor()

    try:
        sql = """
            UPDATE turnos
            SET estado = %s
            WHERE id = %s
        """

        cursor.execute(sql, (estado, id_turno))

        if cursor.rowcount == 0:
            raise ValueError("El turno no existe.")

        conexion.commit()

    except Exception:
        conexion.rollback()
        raise

    finally:
        cursor.close()
        conexion.close()




# CHECK-IN MEDIANTE CÓDIGO
def realizar_checkin(id_turno, codigo):

    conexion = get_connection()
    cursor = conexion.cursor(dictionary=True)

    try:
        sql = """
            SELECT codigo_enviado_mail, estado
            FROM turnos
            WHERE id = %s
        """

        cursor.execute(sql, (id_turno,))
        turno = cursor.fetchone()

        if not turno:
            raise ValueError("El turno no existe.")

        if turno['codigo_enviado_mail'] != codigo:
            raise ValueError("El código ingresado es incorrecto.")

        if turno['estado'] != 'reservado':
            raise ValueError("El turno no está disponible para check-in.")

        sql_actualizar = """
            UPDATE turnos
            SET horario_codigo_recepcionado = NOW(),
                estado = 'confirmado'
            WHERE id = %s
        """

        cursor.execute(sql_actualizar, (id_turno,))
        conexion.commit()

    except Exception:
        conexion.rollback()
        raise

    finally:
        cursor.close()
        conexion.close()
