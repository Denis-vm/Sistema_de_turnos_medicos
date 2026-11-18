import os
import ssl
import smtplib

from email.message import EmailMessage
from email.utils import formataddr
from pathlib import Path
from dotenv import load_dotenv


# Cargar las variables del archivo .env
RUTA_ENV = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(RUTA_ENV)


def enviar_correo(
    destinatario,
    asunto,
    mensaje_texto,
    mensaje_html=None,
    archivo_adjunto=None,
    nombre_adjunto="codigo_qr.png"
):

    # Obtener la configuración del correo.
    servidor = os.getenv("MAIL_SERVER")
    puerto = int(os.getenv("MAIL_PORT", "587"))
    usuario = os.getenv("MAIL_USERNAME")
    contrasena = os.getenv("MAIL_PASSWORD")

    nombre_remitente = os.getenv(
        "MAIL_FROM_NAME",
        "Centro Médico Salud Integral"
    )

    # Comprobar las credenciales.
    if not servidor or not usuario or not contrasena:
        raise ValueError(
            "Falta configurar el servidor o las credenciales del correo."
        )

    # Crear el mensaje.
    correo = EmailMessage()

    correo["Subject"] = asunto
    correo["From"] = formataddr((nombre_remitente, usuario))
    correo["To"] = destinatario

    correo.set_content(mensaje_texto)

    # Agregar contenido HTML si existe.
    if mensaje_html:
        correo.add_alternative(mensaje_html, subtype="html")

    # Adjuntar el código QR si fue proporcionado.
    if archivo_adjunto:
        correo.add_attachment(
            archivo_adjunto,
            maintype="image",
            subtype="png",
            filename=nombre_adjunto
        )

    # Conectar con Gmail y enviar.
    contexto = ssl.create_default_context()

    with smtplib.SMTP(servidor, puerto) as smtp:
        smtp.starttls(context=contexto)
        smtp.login(usuario, contrasena)
        smtp.send_message(correo)

    return True
