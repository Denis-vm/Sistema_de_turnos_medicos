
from flask import Blueprint, jsonify, request

from backend.services.autenticacion_service import (iniciar_sesion, renovar_acceso, cerrar_sesion)


autenticacion_bp = Blueprint("autenticacion", __name__)


# POST /auth/login
@autenticacion_bp.route("/login", methods=["POST"])
def login():

    # Recibir los datos enviados por el frontend
    datos = request.get_json(silent=True)

    # Solicitar al service que autentique al usuario
    resultado, error, tipo_error = iniciar_sesion(datos)

    # Comprobar si ocurrió algún error
    if error is not None:

        if tipo_error == "validacion":
            return jsonify({"error": error}), 400

        if tipo_error == "credenciales":
            return jsonify({"error": error}), 401

        return jsonify({"error": error}), 500

    # Si las credenciales son correctas, devolver los tokens
    return jsonify(resultado), 200


# POST /auth/refresh
@autenticacion_bp.route("/refresh", methods=["POST"])
def refresh():

    datos = request.get_json(silent=True)

    if not isinstance(datos, dict):
        return jsonify({"error": "Debes enviar un JSON válido"}), 400

    token = datos.get("refresh_token")

    if not isinstance(token, str) or not token:
        return jsonify({"error": "Falta el refresh token"}), 400

    resultado, error, tipo_error = renovar_acceso(token)

    if error is not None:

        if tipo_error == "token_invalido":
            return jsonify({"error": error}), 401

        return jsonify({"error": error}), 500

    return jsonify(resultado), 200


# POST /auth/logout
@autenticacion_bp.route("/logout", methods=["POST"])
def logout():

    # Obtener el token enviado por el cliente
    autorizacion = request.headers.get("Authorization", "")

    partes = autorizacion.split()

    # Comprobar que se recibió un Bearer token
    if len(partes) != 2 or partes[0].lower() != "bearer":
        return jsonify({"error": "Token de acceso no proporcionado"}), 401

    token = partes[1]

    # Solicitar el cierre de sesión al service
    resultado, error, tipo_error = cerrar_sesion(token)

    if error is not None:

        if tipo_error == "token_invalido":
            return jsonify({"error": error}), 401

        return jsonify({"error": error}), 500

    return jsonify({
        "mensaje": "Sesión cerrada correctamente"
    }), 200
