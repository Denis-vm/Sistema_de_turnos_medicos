
from flask import Blueprint, jsonify, request
from backend.services.medicos_service import listar_medicos, obtener_medico_por_id, crear_medico, modificar_medico, eliminar_medico, listar_medicos_por_especialidad, obtener_agenda_medico
from backend.validators.autenticacion_validador import validar_acceso
medicos_bp = Blueprint("medicos", __name__)

@medicos_bp.route("", methods=["GET"])
def obtener_medicos():
    medicos = listar_medicos()
    return jsonify(medicos), 200


@medicos_bp.route("/<int:id_medico>", methods=["GET"])
def obtener_medico(id_medico):
    medico = obtener_medico_por_id(id_medico)

    if medico is None:
        return jsonify({"error": "Médico no encontrado"}), 404

    return jsonify(medico), 200



# POST /medicos
@medicos_bp.route("", methods=["POST"])
def registrar_medico():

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

    if not isinstance(datos, dict):
        return jsonify({"error": "Debes enviar un JSON válido"}), 400

    id_nuevo, error = crear_medico(datos)

    if error is not None:
        return jsonify({"error": error}), 400

    if id_nuevo is None:
        return jsonify({"error": "No se pudo registrar el médico"}), 500

    return jsonify({
        "mensaje": "Médico registrado correctamente",
        "id": id_nuevo
    }), 201


# PATCH /medicos/{id}
@medicos_bp.route("/<int:id_medico>", methods=["PATCH"])
def actualizar_medico(id_medico):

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

    if not isinstance(datos, dict) or not datos:
        return jsonify({"error": "Debes enviar datos para modificar"}), 400

    resultado, error, tipo_error = modificar_medico(id_medico, datos)

    if error is not None:

        if tipo_error == "no_encontrado":
            return jsonify({"error": error}), 404

        if tipo_error == "conflicto":
            return jsonify({"error": error}), 409

        if tipo_error == "error_bd":
            return jsonify({"error": error}), 500

        return jsonify({"error": error}), 400

    return jsonify({"mensaje": "Médico actualizado correctamente"}), 200



# DELETE /medicos/{id}
@medicos_bp.route("/<int:id_medico>", methods=["DELETE"])
def borrar_medico(id_medico):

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

    resultado, error, tipo_error = eliminar_medico(id_medico)

    if error is not None:

        if tipo_error == "no_encontrado":
            return jsonify({"error": error}), 404

        return jsonify({"error": error}), 500

    return jsonify({
        "mensaje": "Médico desactivado correctamente"
    }), 200




# GET /medicos/especialidad/{id}
@medicos_bp.route("/especialidad/<int:id_especialidad>", methods=["GET"])
def obtener_medicos_por_especialidad(id_especialidad):

    medicos = listar_medicos_por_especialidad(id_especialidad)

    return jsonify(medicos), 200


# GET /medicos/{id}/agenda
@medicos_bp.route("/<int:id_medico>/agenda", methods=["GET"])
def consultar_agenda_medico(id_medico):

    if obtener_medico_por_id(id_medico) is None:
        return jsonify({"error": "Médico no encontrado"}), 404

    agenda = obtener_agenda_medico(id_medico)

    return jsonify(agenda), 200
