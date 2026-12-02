import secrets
import hashlib
import os
from datetime import datetime, timedelta

from backend.db import get_connection
from backend.validators.pacientes import validar_datos_paciente
from backend.services.email_service import enviar_correo
from backend.services.qr_service import generar_qr
from backend.repositories import turnos_repository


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

        ahora = datetime.now()
        if fecha_hora <= ahora:
            raise ValueError("No se puede reservar un turno en una fecha pasada")
        if fecha_hora > ahora + timedelta(days=14):
            raise ValueError("Solo se puede reservar dentro de los proximos 14 dias")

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

        medico = turnos_repository.obtener_medico_para_reserva(
            cursor,
            id_medico
        )

        if not medico:
            raise ValueError("El médico seleccionado no existe.")

        if not medico["activo"]:
            raise ValueError("El médico seleccionado no está activo.")

        # --------------------------------------------------
        # VERIFICAR COBERTURA O ATENCIÓN PARTICULAR
        # --------------------------------------------------

        if id_cobertura is not None:

            cobertura = turnos_repository.verificar_cobertura_medico(
                cursor,
                id_medico,
                id_cobertura
            )

            if not cobertura:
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

        consultorio = turnos_repository.verificar_consultorio_reserva(
            cursor,
            id_consultorio
        )

        if not consultorio:
            raise ValueError("El consultorio seleccionado no existe.")

        # --------------------------------------------------
        # VERIFICAR AGENDA DEL MÉDICO
        # --------------------------------------------------

        dia_semana = obtener_nombre_dia(fecha_hora)

        agendas = turnos_repository.obtener_agendas_para_reserva(
            cursor,
            id_medico,
            id_consultorio,
            dia_semana
        )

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

        turno_existente = turnos_repository.buscar_turno_superpuesto(
            cursor,
            id_medico,
            id_consultorio,
            fecha_hora,
            duracion
        )

        if turno_existente:
            raise ValueError(
                "El horario seleccionado ya fue reservado."
            )

        # --------------------------------------------------
        # BUSCAR O REGISTRAR PACIENTE POR DNI
        # --------------------------------------------------

        paciente = turnos_repository.buscar_paciente_por_dni_reserva(
            cursor,
            data["dni"]
        )

        if paciente:
            id_paciente = paciente["id"]

        else:

            id_paciente = turnos_repository.crear_paciente_reserva(
                cursor,
                data
            )

        # --------------------------------------------------
        # GENERAR CÓDIGO DE CONFIRMACIÓN
        # --------------------------------------------------

        codigo_confirmacion = secrets.token_hex(8)

        # --------------------------------------------------
        # INSERTAR TURNO
        # --------------------------------------------------

        id_turno = turnos_repository.insertar_turno_reserva(
            cursor,
            fecha_hora,
            codigo_confirmacion,
            modalidad_pago,
            id_paciente,
            id_medico,
            id_consultorio,
            id_cobertura
        )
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
    turnos_repository.actualizar_estados_automaticos()
    return turnos_repository.obtener_todos_los_turnos()


def obtener_turnos_por_medico(id_medico):
    turnos_repository.actualizar_estados_automaticos()
    return turnos_repository.obtener_turnos_por_medico(id_medico)

# --------------------------------------------------
# OBTENER UN TURNO POR ID
# --------------------------------------------------

def obtener_turno_por_id(id_turno):
    return turnos_repository.obtener_turno_por_id(id_turno)


# --------------------------------------------------
# OBTENER DATOS PARA EL CORREO
# --------------------------------------------------

def obtener_datos_correo_turno(id_turno):
    return turnos_repository.obtener_datos_correo_turno(id_turno)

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
    numero_turno = id_turno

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

    turnos_repository.guardar_token_gestion(
        id_turno,
        token_hash,
        fecha_expiracion
    )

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
Número de turno: {numero_turno}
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
                <li><strong>Número de turno:</strong> {numero_turno}</li>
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
    return turnos_repository.cancelar_turno(id_turno)

# --------------------------------------------------
# CAMBIAR ESTADO DEL TURNO
# --------------------------------------------------

def cambiar_estado_turno(id_turno, estado):
    return turnos_repository.cambiar_estado_turno(
        id_turno,
        estado
    )



# --------------------------------------------------
# CHECK-IN MEDIANTE CÓDIGO
# --------------------------------------------------
def realizar_checkin(id_turno, codigo):

    conexion = get_connection()
    cursor = conexion.cursor(dictionary=True)

    try:
        conexion.start_transaction()

        turno = turnos_repository.obtener_turno_para_checkin(
            cursor,
            id_turno
        )

        if not turno:
            raise ValueError("El turno no existe.")

        if turno["codigo_enviado_mail"] != codigo:
            raise ValueError("El código ingresado es incorrecto.")

        if turno["estado"] != "reservado":
            raise ValueError(
                "El turno no está disponible para check-in."
            )

        turnos_repository.actualizar_checkin(
            cursor,
            id_turno
        )

        # Obtener los datos del turno después de registrar la llegada.
        datos_turno = turnos_repository.obtener_datos_correo_turno(
            id_turno,
            cursor
        )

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

    resultados = turnos_repository.obtener_turno_por_codigo(codigo)

    if not resultados:
        raise ValueError(
            "El código QR no corresponde a ningún turno."
        )

    if len(resultados) > 1:
        raise ValueError(
            "El código QR no identifica un turno único."
        )

    id_turno = resultados[0]["id"]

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
        turno = turnos_repository.obtener_turno_por_token(
            cursor,
            token_hash
        )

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

        turnos_repository.cancelar_turno_por_token(
            cursor,
            turno["id"]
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