from flask import Blueprint, jsonify, request

from backend.services.coberturas import (
    obtener_todas_las_coberturas,
    obtener_cobertura,
    registrar_cobertura,
    modificar_cobertura,
    dar_de_baja_cobertura
)

from backend.validators.permisos import requiere_personal_autorizado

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
@requiere_personal_autorizado
def post_cobertura():

    datos = request.get_json(silent=True)

    resultado, codigo = registrar_cobertura(datos)

    return jsonify(resultado), codigo


@coberturas_bp.route("/<int:id>", methods=["PATCH"])
@requiere_personal_autorizado
def patch_cobertura(id):

    datos = request.get_json(silent=True)

    resultado, codigo = modificar_cobertura(id, datos)

    return jsonify(resultado), codigo


@coberturas_bp.route("/<int:id>", methods=["DELETE"])
@requiere_personal_autorizado
def delete_cobertura(id):

    resultado, codigo = dar_de_baja_cobertura(id)

    return jsonify(resultado), codigo
