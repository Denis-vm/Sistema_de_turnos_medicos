from flask import Blueprint, jsonify, request

from backend.services.coberturas import (
    obtener_todas_las_coberturas,
    obtener_cobertura,
    registrar_cobertura,
    modificar_cobertura,
    dar_de_baja_cobertura
)

from backend.validators.autenticacion_validador import validar_acceso

coberturas_bp = Blueprint("coberturas", __name__)


@coberturas_bp.route("/", methods=["GET"])
def get_coberturas():
    coberturas = obtener_todas_las_coberturas()

    if coberturas is None:
        return jsonify({"error": "Error al obtener las coberturas"}), 500

    return jsonify(coberturas), 200


@coberturas_bp.route("/<int:id>", methods=["GET"])
def get_cobertura(id):
    cobertura = obtener_cobertura(id)

    if cobertura is None:
        return jsonify({"error": "La cobertura no existe"}), 404

    return jsonify(cobertura), 200


@coberturas_bp.route("/", methods=["POST"])
def post_cobertura():

    # Comprobar que el usuario esté autenticado
    contenido, error, tipo_error = validar_acceso(
        request.headers.get("Authorization", "")
    )

    if error is not None:

        if tipo_error == "configuracion":
            return jsonify({"error": "Error de autenticación"}), 500

        return jsonify({
            "error": "Token inválido o no proporcionado"
        }), 401

    datos = request.get_json(silent=True)

    resultado, codigo = registrar_cobertura(datos)

    return jsonify(resultado), codigo


@coberturas_bp.route("/<int:id>", methods=["PATCH"])
def patch_cobertura(id):


    # Comprobar que el usuario esté autenticado
    contenido, error, tipo_error = validar_acceso(
        request.headers.get("Authorization", "")
    )

    if error is not None:

        if tipo_error == "configuracion":
            return jsonify({"error": "Error de autenticación"}), 500

        return jsonify({
            "error": "Token inválido o no proporcionado"
        }), 401
    datos = request.get_json(silent=True)

    resultado, codigo = modificar_cobertura(id, datos)

    return jsonify(resultado), codigo


@coberturas_bp.route("/<int:id>", methods=["DELETE"])
def delete_cobertura(id):

    # Comprobar que el usuario esté autenticado
    contenido, error, tipo_error = validar_acceso(
        request.headers.get("Authorization", "")
    )

    if error is not None:

        if tipo_error == "configuracion":
            return jsonify({"error": "Error de autenticación"}), 500

        return jsonify({
            "error": "Token inválido o no proporcionado"
        }), 401

    resultado, codigo = dar_de_baja_cobertura(id)

    return jsonify(resultado), codigo
