
from functools import wraps
from flask import request, jsonify
from backend.validators.autenticacion_validador import validar_acceso


def requiere_personal_autorizado(funcion):

    @wraps(funcion)
    def wrapper(*args, **kwargs):

        # Verificar el token del usuario
        usuario, error, tipo_error = validar_acceso(
            request.headers.get("Authorization", "")
        )

        if error is not None:
            if tipo_error == "configuracion":
                return jsonify({"error": "Error de autenticación"}), 500

            return jsonify({"error": "Token inválido"}), 401

        # Comprobar el rol
        if usuario is None or usuario.get("rol") not in (
            "administrador", "recepcionista"
        ):
            return jsonify({"error": "No autorizado"}), 403

        # Si está autorizado, ejecutar la función original
        return funcion(*args, **kwargs)

    return wrapper

def requiere_administrador(fuction):
    @wraps(function)
    def wrapper(*args, **kwargs):
        usuario, error, tipo_error = validar_acceso(
            request.headers.get("Authorization", "")
        )

        if error is not None:
            if tipo_error == "configuracion":
                return jsonify({"error": "Error de autenticación"}), 500

            return jsonify({"error": "Token invalido."}), 401

        if usuario.get("rol") != "administrador":
            return jsonify({"error": "No autorizado."}), 403

        return fuction(*args, **kwargs)
    return wrapper
