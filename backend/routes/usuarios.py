
from flask import Blueprint, jsonify, request
from backend.services.usuarios_service import listar_usuarios, obtener_usuario_por_id, crear_usuario, existe_email, modificar_usuario

usuarios_bp = Blueprint("usuarios", __name__)


@usuarios_bp.route("", methods=["GET"])
def obtener_usuarios():
    usuarios = listar_usuarios()
    return jsonify(usuarios), 200


@usuarios_bp.route("/<int:id_usuario>", methods=["GET"])
def obtener_usuario(id_usuario):
    usuario = obtener_usuario_por_id(id_usuario)

    if usuario is None:
        return jsonify({"error": "Usuario no encontrado"}), 404

    return jsonify(usuario), 200


@usuarios_bp.route("", methods=["POST"])
def registrar_usuario():
    datos = request.get_json(silent=True)

    if not isinstance(datos, dict):
        return jsonify({"error": "Debes enviar un JSON válido"}), 400

    campos = ["nombre", "apellido", "email", "password", "rol"]

    for campo in campos:
        if campo not in datos or not isinstance(datos[campo], str) or not datos[campo].strip():
            return jsonify({"error": f"Falta o es inválido el campo {campo}"}), 400

    if datos["rol"] not in ["administrador", "recepcionista"]:
        return jsonify({"error": "Rol no válido"}), 400

    email = datos["email"].strip().lower()

    if "@" not in email:
        return jsonify({"error": "Email no válido"}), 400

    if len(datos["password"]) < 8:
        return jsonify({"error": "La contraseña debe tener al menos 8 caracteres"}), 400

    if existe_email(email):
        return jsonify({"error": "El email ya está registrado"}), 409

    id_nuevo = crear_usuario(
        datos["nombre"].strip(),
        datos["apellido"].strip(),
        email,
        datos["password"],
        datos["rol"]
    )

    return jsonify({
        "mensaje": "Usuario registrado correctamente",
        "id": id_nuevo
    }), 201


@usuarios_bp.route("/<int:id_usuario>", methods=["PATCH"])
def actualizar_usuario(id_usuario):
    datos = request.get_json(silent=True)

    if not isinstance(datos, dict) or not datos:
        return jsonify({"error": "Debes enviar datos para modificar"}), 400

    usuario = obtener_usuario_por_id(id_usuario)

    if usuario is None:
        return jsonify({"error": "Usuario no encontrado"}), 404

    campos = ["nombre", "apellido", "email", "rol"]

    for campo in datos:
        if campo not in campos:
            return jsonify({"error": "Campo no permitido"}), 400

        if not isinstance(datos[campo], str) or not datos[campo].strip():
            return jsonify({"error": f"Valor inválido para {campo}"}), 400

        datos[campo] = datos[campo].strip()

    if "rol" in datos:
        if datos["rol"] not in ["administrador", "recepcionista"]:
            return jsonify({"error": "Rol no válido"}), 400

    if "email" in datos:
        email = datos["email"].lower()
        datos["email"] = email

        if "@" not in email or len(email) > 150:
            return jsonify({"error": "Email no válido"}), 400

        if email != usuario["email"] and existe_email(email):
            return jsonify({"error": "El email ya está registrado"}), 409

    for campo in ["nombre", "apellido"]:
        if campo in datos and len(datos[campo]) > 75:
            return jsonify({"error": f"El campo {campo} es demasiado largo"}), 400

    modificar_usuario(id_usuario, datos)

    return jsonify({"mensaje": "Usuario actualizado correctamente"}), 200
