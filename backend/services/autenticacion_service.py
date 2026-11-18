
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path
from uuid import uuid4

import jwt
from dotenv import load_dotenv
from werkzeug.security import check_password_hash
from backend.repositories import usuarios_repository, sesiones_repository


# Cargar la clave secreta desde nuestro archivo .env
load_dotenv(Path(__file__).resolve().parents[2] / ".env")


# Generar los tokens de acceso y renovación
def generar_tokens(id_usuario, rol, id_sesion):

    clave = os.getenv("JWT_SECRET_KEY")

    if not clave:
        raise ValueError("Falta configurar JWT_SECRET_KEY")

    ahora = datetime.now(timezone.utc)

    # Duración de cada token
    vence_acceso = ahora + timedelta(hours=8)
    vence_renovacion = ahora + timedelta(days=7)

    # Token para acceder al sistema
    contenido_acceso = {
        "sub": str(id_usuario),
        "rol": rol,
        "sid": id_sesion,
        "tipo": "access",
        "jti": str(uuid4()),
        "iat": ahora,
        "exp": vence_acceso
    }

    # Token para renovar el acceso
    contenido_renovacion = {
        "sub": str(id_usuario),
        "sid": id_sesion,
        "tipo": "refresh",
        "jti": str(uuid4()),
        "iat": ahora,
        "exp": vence_renovacion
    }

    token_acceso = jwt.encode(
        contenido_acceso,
        clave,
        algorithm="HS256"
    )

    token_renovacion = jwt.encode(
        contenido_renovacion,
        clave,
        algorithm="HS256"
    )

    return token_acceso, token_renovacion, vence_renovacion


# Comprobar credenciales e iniciar sesión
def iniciar_sesion(datos):

    # Validar los datos recibidos
    if not isinstance(datos, dict):
        return None, "Datos inválidos", "validacion"

    email = datos.get("email")
    password = datos.get("password")

    if not isinstance(email, str) or not isinstance(password, str):
        return None, "Email y contraseña obligatorios", "validacion"

    email = email.strip().lower()

    if not email or not password:
        return None, "Email y contraseña obligatorios", "validacion"

    # Buscar al usuario
    usuario = usuarios_repository.buscar_usuario_para_login(email)

    # Comprobar que exista y esté activo
    if usuario is None or usuario["activo"] != 1:
        return None, "Credenciales incorrectas", "credenciales"

    # Verificar la contraseña
    if not check_password_hash(usuario["password_hash"], password):
        return None, "Credenciales incorrectas", "credenciales"

    # Crear un identificador único para la sesión
    id_sesion = str(uuid4())

    # Generar nuestros dos JWT
    try:
        token_acceso, token_renovacion, vencimiento = generar_tokens(
            usuario["id"],
            usuario["rol"],
            id_sesion
        )
    except ValueError:
        return None, "Falta configurar la clave JWT", "configuracion"

    # Preparar la fecha de vencimiento para MySQL
    expira_bd = vencimiento.strftime("%Y-%m-%d %H:%M:%S")

    # Registrar la sesión en la base de datos
    registro = sesiones_repository.registrar_sesion(
        id_sesion,
        usuario["id"],
        expira_bd
    )

    if registro != 1:
        return None, "No se pudo registrar la sesión", "error_bd"

    # Devolver los tokens si el login fue correcto
    resultado = {
        "access_token": token_acceso,
        "refresh_token": token_renovacion,
        "token_type": "Bearer"
    }

    return resultado, None, None


# Verificar un JWT y comprobar que su sesión siga activa
def verificar_token(token, tipo_esperado="access"):

    # Comprobar que se recibió un token
    if not isinstance(token, str) or not token:
        return None, "Token no proporcionado", "token_invalido"

    clave = os.getenv("JWT_SECRET_KEY")

    if not clave:
        return None, "Falta configurar la clave JWT", "configuracion"

    # Verificar firma, vencimiento y campos obligatorios
    try:
        contenido = jwt.decode(
            token,
            clave,
            algorithms=["HS256"],
            options={
                "require": ["sub", "sid", "tipo", "jti", "iat", "exp"]
            }
        )

    except jwt.ExpiredSignatureError:
        return None, "El token venció", "token_invalido"

    except jwt.InvalidTokenError:
        return None, "Token inválido", "token_invalido"

    # Comprobar para qué puede utilizarse el token
    if contenido["tipo"] != tipo_esperado:
        return None, "Tipo de token incorrecto", "token_invalido"

    id_usuario = contenido["sub"]
    id_sesion = contenido["sid"]

    # Comprobar los identificadores
    if not isinstance(id_usuario, str) or not id_usuario.isdigit():
        return None, "Token inválido", "token_invalido"

    if not isinstance(id_sesion, str) or not id_sesion:
        return None, "Token inválido", "token_invalido"

    if not isinstance(contenido["jti"], str) or not contenido["jti"]:
        return None, "Token inválido", "token_invalido"

    # Buscar la sesión en MySQL
    sesion = sesiones_repository.buscar_sesion(id_sesion)

    if sesion is None:
        return None, "Sesión no encontrada", "token_invalido"

    if sesion["revocada"] != 0:
        return None, "La sesión fue cerrada", "token_invalido"

    # Verificar que la sesión pertenezca al usuario
    if sesion["id_usuario"] != int(id_usuario):
        return None, "Token inválido", "token_invalido"

    # Comprobar el vencimiento de la sesión en UTC
    ahora = datetime.now(timezone.utc).replace(tzinfo=None)
    expira_en = sesion["expira_en"]

    if not isinstance(expira_en, datetime) or ahora >= expira_en:
        return None, "La sesión venció", "token_invalido"

    # Comprobar que el usuario siga activo
    usuario = usuarios_repository.obtener_usuario_por_id(int(id_usuario))

    if usuario is None:
        return None, "Usuario no disponible", "token_invalido"

    return contenido, None, None


# Renovar el token de acceso
def renovar_acceso(token_renovacion):

    # Verificar que sea un refresh token válido
    contenido, error, tipo_error = verificar_token(
        token_renovacion, "refresh"
    )

    if error is not None:
        return None, error, tipo_error

    # Obtener los datos actuales del usuario
    id_usuario = int(contenido["sub"])
    usuario = usuarios_repository.obtener_usuario_por_id(id_usuario)

    if usuario is None:
        return None, "Usuario no disponible", "token_invalido"

    clave = os.getenv("JWT_SECRET_KEY")

    if not clave:
        return None, "Falta configurar la clave JWT", "configuracion"

    # Generar un nuevo access token de 8 horas
    ahora = datetime.now(timezone.utc)

    nuevo_contenido = {
        "sub": str(usuario["id"]),
        "rol": usuario["rol"],
        "sid": contenido["sid"],
        "tipo": "access",
        "jti": str(uuid4()),
        "iat": ahora,
        "exp": ahora + timedelta(hours=8)
    }

    nuevo_token = jwt.encode(
        nuevo_contenido,
        clave,
        algorithm="HS256"
    )

    resultado = {
        "access_token": nuevo_token,
        "token_type": "Bearer"
    }

    return resultado, None, None


# Cerrar sesión y revocar sus tokens
def cerrar_sesion(token):

    # Verificar el token de acceso
    contenido, error, tipo_error = verificar_token(token)

    if error is not None:
        return False, error, tipo_error

    # Obtener el ID de la sesión
    id_sesion = contenido["sid"]

    # Revocar la sesión en MySQL
    resultado = sesiones_repository.revocar_sesion(id_sesion)

    if resultado is None:
        return False, "No se pudo cerrar la sesión", "error_bd"

    if resultado != 1:
        return False, "La sesión ya no está activa", "token_invalido"

    return True, None, None
