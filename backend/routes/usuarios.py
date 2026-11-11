
from flask import Blueprint, jsonify, request
from backend.services.usuarios_service import listar_usuarios, obtener_usuario_por_id, crear_usuario, modificar_usuario
from backend.services.autenticacion_service import verificar_token


usuarios_bp = Blueprint("usuarios", __name__)



# GET /usuarios
@usuarios_bp.route("", methods=["GET"])
def obtener_usuarios():

    autorizacion = request.headers.get("Authorization", "")
    partes = autorizacion.split()

    if len(partes) != 2 or partes[0].lower() != "bearer":
        return jsonify({"error": "Token de acceso no proporcionado"}), 401

    token = partes[1]

    contenido, error, tipo_error = verificar_token(token)

    if error is not None:

        if tipo_error == "configuracion":
            return jsonify({"error": "Error de autenticación"}), 500

        return jsonify({"error": "Token inválido o sesión no disponible"}), 401

    usuarios = listar_usuarios()

    return jsonify(usuarios), 200



@usuarios_bp.route("/<int:id_usuario>", methods=["GET"])
def obtener_usuario(id_usuario):
    usuario = obtener_usuario_por_id(id_usuario)

    if usuario is None:
        return jsonify({"error": "Usuario no encontrado"}), 404

    return jsonify(usuario), 200


# POST /usuarios
@usuarios_bp.route("", methods=["POST"])
def registrar_usuario():

    datos = request.get_json(silent=True)

    if not isinstance(datos, dict):
        return jsonify({"error": "Debes enviar un JSON válido"}), 400

    id_nuevo, error, tipo_error = crear_usuario(datos)

    if error is not None:

        if tipo_error == "conflicto":
            return jsonify({"error": error}), 409

        if tipo_error == "error_bd":
            return jsonify({"error": error}), 500

        return jsonify({"error": error}), 400

    return jsonify({
        "mensaje": "Usuario registrado correctamente",
        "id": id_nuevo
    }), 201



# PATCH /usuarios/{id}
@usuarios_bp.route("/<int:id_usuario>", methods=["PATCH"])
def actualizar_usuario(id_usuario):

    datos = request.get_json(silent=True)

    if not isinstance(datos, dict) or not datos:
        return jsonify({"error": "Debes enviar datos para modificar"}), 400

    resultado, error, tipo_error = modificar_usuario(id_usuario, datos)

    if error is not None:

        if tipo_error == "no_encontrado":
            return jsonify({"error": error}), 404

        if tipo_error == "conflicto":
            return jsonify({"error": error}), 409

        if tipo_error == "error_bd":
            return jsonify({"error": error}), 500

        return jsonify({"error": error}), 400

    return jsonify({
        "mensaje": "Usuario actualizado correctamente"
    }), 200
