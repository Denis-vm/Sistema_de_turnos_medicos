import secrets
import hashlib
import os
from datetime import datetime, timedelta

from backend.db import get_connection
from backend.validators.pacientes import validar_datos_paciente
from backend.services.email_service import enviar_correo
from backend.services.qr_service import generar_qr


# --------------------------------------------------
# FUNCIONES AUXILIARES
# --------------------------------------------------

def obtener_nombre_dia(fecha):
    dias = [
        "lunes",
        "martes",
        "miércoles",
        "jueves",
        "viernes",
        "sábado",
        "domingo"
    ]

    return dias[fecha.weekday()]


def hora_a_segundos(hora):
    """
    Convierte una hora en segundos desde las 00:00.
    Acepta timedelta, datetime.time y texto HH:MM:SS.
    """

    if isinstance(hora, timedelta):
        return int(hora.total_seconds())

    if hasattr(hora, "hour"):
        return (
            hora.hour * 3600
            + hora.minute * 60
            + hora.second
        )

    partes = str(hora).split(":")

    horas = int(partes[0])
    minutos = int(partes[1])
    segundos = int(partes[2]) if len(partes) > 2 else 0

    return horas * 3600 + minutos * 60 + segundos


# --------------------------------------------------
# CREAR UN TURNO
# --------------------------------------------------

def crear_turno(data):

    # Validar los datos del paciente.
    error_validacion = validar_datos_paciente(data)

    if error_validacion:
        raise ValueError(error_validacion)

    conexion = get_connection()
    cursor = conexion.cursor(dictionary=True)

    try:
        conexion.start_transaction()

        # Obtener los identificadores.
        id_medico = int(data["id_medico"])
        id_consultorio = int(data["id_consultorio"])

        # Normalizar la fecha y hora.
        fecha_texto = str(data["fecha_hora"]).replace("T", " ")

        try:
            fecha_hora = datetime.strptime(
                fecha_texto,
                "%Y-%m-%d %H:%M:%S"
            )
        except ValueError:
            fecha_hora = datetime.strptime(
                fecha_texto,
                "%Y-%m-%d %H:%M"
            )

        # Obtener la cobertura.
        id_cobertura = data.get("id_cobertura")

        if id_cobertura not in (None, ""):
            id_cobertura = int(id_cobertura)
        else:
            id_cobertura = None

        # Determinar la modalidad de pago.
        modalidad_pago = (
            "cobertura" if id_cobertura is not None else "particular"
        )

        # --------------------------------------------------
        # VERIFICAR MÉDICO
        # --------------------------------------------------

        sql_medico = """
            SELECT id, acepta_particular, activo
            FROM medicos
            WHERE id = %s
        """

        cursor.execute(sql_medico, (id_medico,))
        medico = cursor.fetchone()

        if not medico:
            raise ValueError("El médico seleccionado no existe.")

        if not medico["activo"]:
            raise ValueError("El médico seleccionado no está activo.")

        # --------------------------------------------------
        # VERIFICAR COBERTURA O ATENCIÓN PARTICULAR
        # --------------------------------------------------

        if id_cobertura is not None:

            sql_cobertura = """
                SELECT c.id
                FROM coberturas c
                INNER JOIN medico_cobertura mc
                    ON mc.id_cobertura = c.id
                WHERE mc.id_medico = %s
                  AND mc.id_cobertura = %s
                  AND c.activa = 1
                  AND c.aceptada_por_clinica = 1
            """

            cursor.execute(
                sql_cobertura,
                (id_medico, id_cobertura)
            )

            if not cursor.fetchone():
                raise ValueError(
                    "El médico no acepta la cobertura seleccionada "
                    "o la cobertura no está activa."
                )

        else:

            if not medico["acepta_particular"]:
                raise ValueError(
                    "El médico no acepta atención particular."
                )

        # --------------------------------------------------
        # VERIFICAR CONSULTORIO
        # --------------------------------------------------

        sql_consultorio = """
            SELECT id
            FROM consultorios
            WHERE id = %s
        """

        cursor.execute(sql_consultorio, (id_consultorio,))

        if not cursor.fetchone():
            raise ValueError("El consultorio seleccionado no existe.")

        # --------------------------------------------------
        # VERIFICAR AGENDA DEL MÉDICO
        # --------------------------------------------------

        dia_semana = obtener_nombre_dia(fecha_hora)

        sql_agenda = """
            SELECT
                id,
                duracion_turno,
                hora_inicio,
                hora_fin
            FROM agenda
            WHERE id_medico = %s
            AND id_consultorio = %s
            AND dia_semana = %s
            FOR UPDATE
        """


        cursor.execute(
            sql_agenda,
            (id_medico, id_consultorio, dia_semana)
        )

        agendas = cursor.fetchall()

        agenda_seleccionada = None

        hora_solicitada = (
            fecha_hora.hour * 3600
            + fecha_hora.minute * 60
            + fecha_hora.second
        )

        for agenda in agendas:

            duracion = agenda["duracion_turno"]

            inicio = hora_a_segundos(agenda["hora_inicio"])
            fin = hora_a_segundos(agenda["hora_fin"])

            fin_turno = hora_solicitada + duracion * 60

            minutos_desde_inicio = (
                hora_solicitada - inicio
            ) // 60

            if (
                hora_solicitada >= inicio
                and fin_turno <= fin
                and (hora_solicitada - inicio) % (duracion * 60) == 0
            ):
                agenda_seleccionada = agenda
                break

        if not agenda_seleccionada:
            raise ValueError(
                "El horario seleccionado no pertenece a una agenda disponible."
            )

        duracion = agenda_seleccionada["duracion_turno"]

        # --------------------------------------------------
        # VERIFICAR QUE NO EXISTA OTRO TURNO SUPERPUESTO
        # --------------------------------------------------

        sql_turno_existente = """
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
                "El horario seleccionado ya fue reservado."
            )

        # --------------------------------------------------
        # BUSCAR O REGISTRAR PACIENTE POR DNI
        # --------------------------------------------------

        sql_paciente = """
            SELECT id
            FROM pacientes
            WHERE dni = %s
            FOR UPDATE
        """

        cursor.execute(sql_paciente, (data["dni"],))
        paciente = cursor.fetchone()

        if paciente:

            id_paciente = paciente["id"]

        else:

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
                    data["dni"],
                    data["nombre"],
                    data["apellido"],
                    data["email"],
                    data["fecha_nacimiento"],
                    data.get("telefono") or None
                )
            )

            id_paciente = cursor.lastrowid

        # --------------------------------------------------
        # GENERAR CÓDIGO DE CONFIRMACIÓN
        # --------------------------------------------------

        codigo_confirmacion = secrets.token_hex(8)

        # --------------------------------------------------
        # INSERTAR TURNO
        # --------------------------------------------------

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
            VALUES (
                %s,
                'reservado',
                %s,
                %s,
                NULL,
                %s,
                %s,
                %s,
                %s
            )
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

        conexion.commit()

        return id_turno

    except Exception:
        conexion.rollback()
        raise

    finally:
        cursor.close()
        conexion.close()


# --------------------------------------------------
# OBTENER TODOS LOS TURNOS
# --------------------------------------------------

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


# --------------------------------------------------
# OBTENER UN TURNO POR ID
# --------------------------------------------------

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


# --------------------------------------------------
# OBTENER DATOS PARA EL CORREO
# --------------------------------------------------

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


# --------------------------------------------------
# ENVIAR CORREO DE CONFIRMACIÓN
# --------------------------------------------------


def enviar_confirmacion_turno(id_turno):

    datos = obtener_datos_correo_turno(id_turno)

    if not datos:
        raise ValueError("No se encontraron los datos del turno.")

    fecha_hora = datos["fecha_hora"]
    fecha = fecha_hora.strftime("%d/%m/%Y")
    hora = fecha_hora.strftime("%H:%M")

    # El código QR se mantiene independiente del token de gestión.
    codigo = datos["codigo_enviado_mail"]
    imagen_qr = generar_qr(codigo)

    # Generar un token seguro para cancelar.
    token = secrets.token_urlsafe(32)

    # Guardar solamente el hash del token en la base de datos.
    token_hash = hashlib.sha256(
        token.encode("utf-8")
    ).hexdigest()

    # El enlace tendrá una validez de 48 horas.
    fecha_expiracion = datetime.now() + timedelta(hours=48)

    conexion = get_connection()
    cursor = conexion.cursor()

    try:
        sql = """
            UPDATE turnos
            SET token_gestion_hash = %s,
                token_gestion_expira_en = %s
            WHERE id = %s
              AND estado = 'reservado'
        """

        cursor.execute(
            sql,
            (token_hash, fecha_expiracion, id_turno)
        )

        if cursor.rowcount == 0:
            raise ValueError(
                "No se pudo generar el enlace de gestión del turno."
            )

        conexion.commit()

    except Exception:
        conexion.rollback()
        raise

    finally:
        cursor.close()
        conexion.close()

    # Construir enlace del frontend
    frontend_url = os.getenv(
        "FRONTEND_URL",
        "http://localhost:5000"
    ).rstrip("/")

    enlace_cancelar = (
        f"{frontend_url}/turno/gestionar"
        f"?token={token}&accion=cancelar"
    )

    asunto = "Confirmación de turno - Centro Médico Salud Integral"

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

Para cancelar tu turno, ingresá en:
{enlace_cancelar}

Estos enlaces son válidos durante 48 horas.

CÓDIGO DE CONFIRMACIÓN

{codigo}

Adjuntamos el código QR que deberás presentar al llegar
al centro médico para realizar el check-in en recepción.

Saludos,
Centro Médico Salud Integral
"""

    mensaje_html = f"""
    <html>
        <body>
            <h2>¡Hola {datos['nombre_paciente']}!</h2>

            <p>Tu turno médico fue reservado correctamente.</p>

            <h3>Datos del turno</h3>

            <ul>
                <li><strong>Médico:</strong>
                    {datos['nombre_medico']} {datos['apellido_medico']}
                </li>
                <li><strong>Especialidad:</strong>
                    {datos['especialidad']}
                </li>
                <li><strong>Fecha:</strong> {fecha}</li>
                <li><strong>Hora:</strong> {hora}</li>
                <li><strong>Consultorio:</strong>
                    {datos['numero_consultorio']}
                </li>
                <li><strong>Piso:</strong> {datos['piso']}</li>
            </ul>

            <h3>Gestioná tu turno</h3>

            <p>
                <a href="{enlace_cancelar}"
                   style="background-color:#dc3545;color:white;
                   padding:12px 20px;text-decoration:none;
                   border-radius:5px;display:inline-block;">
                    Cancelar turno
                </a>
            </p>

            <p>Los enlaces son válidos durante 48 horas.</p>

            <h3>Código de confirmación</h3>
            <p>{codigo}</p>

            <p>
                Adjuntamos el código QR que deberás presentar
                al llegar al centro médico para realizar el check-in.
            </p>

            <p>Saludos,<br>Centro Médico Salud Integral</p>
        </body>
    </html>
    """

    enviar_correo(
        destinatario=datos["email"],
        asunto=asunto,
        mensaje_texto=mensaje_texto,
        mensaje_html=mensaje_html,
        archivo_adjunto=imagen_qr,
        nombre_adjunto="codigo_qr_turno.png"
    )

    return True


# --------------------------------------------------
# CANCELAR UN TURNO
# --------------------------------------------------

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


# --------------------------------------------------
# CAMBIAR ESTADO DEL TURNO
# --------------------------------------------------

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



# --------------------------------------------------
# CHECK-IN MEDIANTE CÓDIGO
# --------------------------------------------------

def realizar_checkin(id_turno, codigo):

    conexion = get_connection()
    cursor = conexion.cursor(dictionary=True)

    try:
        conexion.start_transaction()

        sql = """
            SELECT
                codigo_enviado_mail,
                estado
            FROM turnos
            WHERE id = %s
            FOR UPDATE
        """

        cursor.execute(sql, (id_turno,))
        turno = cursor.fetchone()

        if not turno:
            raise ValueError("El turno no existe.")

        if turno["codigo_enviado_mail"] != codigo:
            raise ValueError("El código ingresado es incorrecto.")

        if turno["estado"] != "reservado":
            raise ValueError(
                "El turno no está disponible para check-in."
            )

        sql_actualizar = """
            UPDATE turnos
            SET horario_codigo_recepcionado = NOW(),
                estado = 'confirmado'
            WHERE id = %s
        """

        cursor.execute(sql_actualizar, (id_turno,))

        # Obtener los datos del turno después de registrar la llegada.
        datos_turno = obtener_datos_correo_turno(id_turno)

        if not datos_turno:
            raise ValueError(
                "No se pudieron obtener los datos del turno."
            )

        conexion.commit()

        return {
            "id_turno": datos_turno["id"],
            "paciente": {
                "nombre": datos_turno["nombre_paciente"],
                "apellido": datos_turno["apellido_paciente"]
            },
            "medico": {
                "nombre": datos_turno["nombre_medico"],
                "apellido": datos_turno["apellido_medico"]
            },
            "especialidad": datos_turno["especialidad"],
            "fecha_hora": datos_turno["fecha_hora"].strftime(
                "%d/%m/%Y %H:%M"
            ),
            "consultorio": datos_turno["numero_consultorio"],
            "piso": datos_turno["piso"],
            "hora_llegada": datetime.now().strftime("%d/%m/%Y %H:%M"),
            "estado": "confirmado"
        }

    except Exception:
        conexion.rollback()
        raise

    finally:
        cursor.close()
        conexion.close()

# --------------------------------------------------
# CHECK-IN MEDIANTE CÓDIGO QR
# --------------------------------------------------

def realizar_checkin_por_codigo(codigo):

    conexion = get_connection()
    cursor = conexion.cursor(dictionary=True)

    try:
        sql = """
            SELECT id
            FROM turnos
            WHERE codigo_enviado_mail = %s
            LIMIT 2
        """

        cursor.execute(sql, (codigo,))
        resultados = cursor.fetchall()

        if not resultados:
            raise ValueError(
                "El código QR no corresponde a ningún turno."
            )

        if len(resultados) > 1:
            raise ValueError(
                "El código QR no identifica un turno único."
            )

        id_turno = resultados[0]["id"]

    finally:
        cursor.close()
        conexion.close()

    # Reutilizar la validación y el registro de llegada existentes.
    return realizar_checkin(id_turno, codigo)


# --------------------------------------------------
# CANCELAR UN TURNO MEDIANTE TOKEN
# --------------------------------------------------

def gestionar_turno(token, accion):

    if not token or not isinstance(token, str):
        raise ValueError("El enlace no es válido.")

    if accion != "cancelar":
        raise ValueError("Desde el correo solamente se puede cancelar el turno.")

    # Calcular el hash del token recibido.
    token_hash = hashlib.sha256(
        token.encode("utf-8")
    ).hexdigest()

    conexion = get_connection()
    cursor = conexion.cursor(dictionary=True)

    try:
        conexion.start_transaction()

        # Buscar y bloquear el turno mientras se procesa la acción.
        sql_buscar = """
            SELECT
                id,
                estado,
                token_gestion_expira_en
            FROM turnos
            WHERE token_gestion_hash = %s
            FOR UPDATE
        """

        cursor.execute(sql_buscar, (token_hash,))
        turno = cursor.fetchone()

        if not turno:
            raise ValueError(
                "El enlace no es válido o ya fue utilizado."
            )

        # Comprobar vencimiento.
        if (
            not turno["token_gestion_expira_en"]
            or turno["token_gestion_expira_en"] <= datetime.now()
        ):
            raise ValueError("El enlace ha vencido.")

        # Solo se pueden gestionar turnos reservados.
        if turno["estado"] != "reservado":
            raise ValueError(
                "El turno ya fue confirmado, cancelado o modificado."
            )

        nuevo_estado = "cancelado"

        # Cambiar el estado e invalidar el token.
        sql_actualizar = """
            UPDATE turnos
            SET estado = %s,
                token_gestion_hash = NULL,
                token_gestion_expira_en = NULL
            WHERE id = %s
        """

        cursor.execute(
            sql_actualizar,
            (nuevo_estado, turno["id"])
        )

        conexion.commit()

        return {
            "id": turno["id"],
            "estado": nuevo_estado
        }

    except Exception:
        conexion.rollback()
        raise

    finally:
        cursor.close()
        conexion.close()
