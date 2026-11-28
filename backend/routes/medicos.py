from flask import Blueprint, jsonify, request

from backend.services.medicos_service import (
    listar_medicos,
    obtener_medico_por_id,
    crear_medico,
    modificar_medico,
    eliminar_medico,
    listar_medicos_por_especialidad,
    obtener_agenda_medico
)

from backend.validators.autenticacion_validador import validar_acceso


medicos_bp = Blueprint("medicos", __name__)


# Comprobar autenticación
def comprobar_autenticacion():
    token = request.headers.get("Authorization")

    if not token:
        return None, (jsonify({"error": "Token de autenticación requerido"}), 401)

    resultado = validar_acceso(token)

    if not resultado:
        return None, (jsonify({"error": "No autorizado"}), 401)

    return resultado, None


# GET /medicos
@medicos_bp.route("", methods=["GET"])
def obtener_medicos():
    medicos = listar_medicos()
    return jsonify(medicos), 200


# GET /medicos/{id}
@medicos_bp.route("/<int:id_medico>", methods=["GET"])
def obtener_medico(id_medico):
    medico = obtener_medico_por_id(id_medico)

    if medico is None:
        return jsonify({"error": "Médico no encontrado"}), 404

    return jsonify(medico), 200


# GET /medicos/especialidad/{id_especialidad}
# También permite filtrar por cobertura o atención particular.
@medicos_bp.route(
    "/especialidad/<int:id_especialidad>",
    methods=["GET"]
)
def obtener_medicos_por_especialidad(id_especialidad):

    id_cobertura = request.args.get("id_cobertura")
    particular = request.args.get("particular", "false").lower()

    if id_cobertura is not None:
        try:
            id_cobertura = int(id_cobertura)
        except ValueError:
            return jsonify({"error": "El ID de cobertura debe ser un entero"}), 400

        if id_cobertura < 1:
            return jsonify({"error": "El ID de cobertura debe ser positivo"}), 400

    if particular not in ("true", "false"):
        return jsonify({"error": "El parámetro particular debe ser true o false"}), 400

    if id_cobertura is not None and particular == "true":
        return jsonify({
            "error": "No se puede filtrar por cobertura y particular al mismo tiempo"
        }), 400

    medicos = listar_medicos_por_especialidad(
        id_especialidad,
        id_cobertura=id_cobertura,
        particular=(particular == "true")
    )

    return jsonify(medicos), 200


# GET /medicos/{id}/agenda
@medicos_bp.route("/<int:id_medico>/agenda", methods=["GET"])
def obtener_agenda(id_medico):

    medico = obtener_medico_por_id(id_medico)

    if medico is None:
        return jsonify({"error": "Médico no encontrado"}), 404

    agenda = obtener_agenda_medico(id_medico)

    return jsonify(agenda), 200


# POST /medicos
@medicos_bp.route("", methods=["POST"])
def registrar_medico():

    usuario, error = comprobar_autenticacion()

    if error:
        return error

    datos = request.get_json(silent=True)

    if not isinstance(datos, dict):
        return jsonify({"error": "Se debe enviar un objeto JSON válido"}), 400

    id_nuevo, error = crear_medico(datos)

    if error:
        return jsonify({"error": error}), 400

    return jsonify({
        "mensaje": "Médico creado correctamente",
        "id": id_nuevo
    }), 201


# PATCH /medicos/{id}
@medicos_bp.route("/<int:id_medico>", methods=["PATCH"])
def actualizar_medico(id_medico):

    usuario, error = comprobar_autenticacion()

    if error:
        return error

    datos = request.get_json(silent=True)

    if not isinstance(datos, dict) or not datos:
        return jsonify({"error": "Se debe enviar un objeto JSON válido y no vacío"}), 400

    resultado, mensaje_error, tipo_error = modificar_medico(
        id_medico,
        datos
    )

    if mensaje_error:
        if tipo_error == "no_encontrado":
            return jsonify({"error": mensaje_error}), 404

        if tipo_error == "conflicto":
            return jsonify({"error": mensaje_error}), 409

        if tipo_error == "error_bd":
            return jsonify({"error": mensaje_error}), 500

        return jsonify({"error": mensaje_error}), 400

    return jsonify({
        "mensaje": "Médico actualizado correctamente"
    }), 200


# DELETE /medicos/{id}
@medicos_bp.route("/<int:id_medico>", methods=["DELETE"])
def dar_de_baja_medico(id_medico):

    usuario, error = comprobar_autenticacion()

    if error:
        return error

    resultado, mensaje_error, tipo_error = eliminar_medico(id_medico)

    if mensaje_error:
        if tipo_error == "no_encontrado":
            return jsonify({"error": mensaje_error}), 404

        return jsonify({"error": mensaje_error}), 500

    return jsonify({
        "mensaje": "Médico desactivado correctamente"
    }), 200
