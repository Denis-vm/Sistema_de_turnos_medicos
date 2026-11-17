from datetime import datetime
from backend.db import get_connection
from backend.validators.pacientes import validar_datos_paciente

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

        # Crear el turno.
        sql_crear_turno = """
            INSERT INTO turnos (
                fecha_hora,
                estado,
                modalidad_pago,
                importe,
                id_paciente,
                id_medico,
                id_consultorio,
                id_cobertura
            )
            VALUES (%s, 'reservado', %s, NULL, %s, %s, %s, %s)
        """

        cursor.execute(
            sql_crear_turno,
            (
                fecha_hora,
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
