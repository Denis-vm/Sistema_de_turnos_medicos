from flask import Blueprint, jsonify, request, current_app

from backend.services.especialidades_service import (
    obtener_todas_las_especialidades,
    obtener_especialidad_por_id,
    crear_especialidad,
    modificar_especialidad,
    eliminar_especialidad
)

from backend.validators.especialidades_validator import (
    validar_nueva_especialidad,
    validar_modificacion_especialidad
)

from backend.validators.permisos import requiere_personal_autorizado

especialidades_bp = Blueprint("especialidades", __name__)


# GET /especialidades
@especialidades_bp.route("/", methods=["GET"])
def get_especialidades():
    try:
        especialidades = obtener_todas_las_especialidades()
        return jsonify(especialidades), 200

    except Exception:
        current_app.logger.exception("Error al obtener especialidades")

        return jsonify({
            "error": "Error al obtener especialidades"
        }), 500


# GET /especialidades/<id>
@especialidades_bp.route("/<int:id_especialidad>", methods=["GET"])
def get_especialidad(id_especialidad):
    try:
        especialidad = obtener_especialidad_por_id(id_especialidad)

        if not especialidad:
            return jsonify({
                "error": "La especialidad no existe"
            }), 404

        return jsonify(especialidad), 200

    except Exception:
        current_app.logger.exception("Error al obtener la especialidad")

        return jsonify({
            "error": "Error al obtener la especialidad"
        }), 500


# POST /especialidades
@especialidades_bp.route("/", methods=["POST"])
@requiere_personal_autorizado
def post_especialidad():
    data = request.get_json(silent=True)

    valido, mensaje = validar_nueva_especialidad(data)

    if not valido:
        return jsonify({"error": mensaje}), 400

    try:
        nuevo_id = crear_especialidad(
            data["nombre"],
            data.get("descripcion", "")
        )

        return jsonify({
            "mensaje": "Especialidad creada correctamente",
            "id": nuevo_id
        }), 201

    except Exception:
        current_app.logger.exception("Error al crear la especialidad")

        return jsonify({
            "error": "Error al crear la especialidad"
        }), 500


# PATCH /especialidades/<id>
@especialidades_bp.route(
    "/<int:id_especialidad>",
    methods=["PATCH"]
)
@requiere_personal_autorizado
def patch_especialidad(id_especialidad):
    data = request.get_json(silent=True)

    valido, mensaje = validar_modificacion_especialidad(data)

    if not valido:
        return jsonify({"error": mensaje}), 400

    try:
        modificar_especialidad(
            id_especialidad,
            nombre=data.get("nombre"),
            descripcion=data.get("descripcion")
        )

        return jsonify({
            "mensaje": "Especialidad modificada correctamente"
        }), 200

    except ValueError as e:
        mensaje = str(e)

        if mensaje == "La especialidad especificada no existe.":
            return jsonify({"error": mensaje}), 404

        current_app.logger.exception(
            "Error inesperado al modificar la especialidad"
        )
        return jsonify({
            "error": "Error al modificar la especialidad"
        }), 500

    except Exception:
        current_app.logger.exception("Error al modificar la especialidad")

        return jsonify({
            "error": "Error al modificar la especialidad"
        }), 500


# DELETE /especialidades/<id>
@especialidades_bp.route(
    "/<int:id_especialidad>",
    methods=["DELETE"]
)
@requiere_personal_autorizado
def delete_especialidad(id_especialidad):
    try:
        eliminar_especialidad(id_especialidad)

        return jsonify({
            "mensaje": "Especialidad eliminada correctamente"
        }), 200

    except ValueError as e:
        mensaje = str(e)

        errores_conocidos = [
            "La especialidad no existe.",
            "No se puede eliminar la especialidad porque tiene medicos asociados."
        ]

        if mensaje in errores_conocidos:
            return jsonify({"error": mensaje}), 400

        current_app.logger.exception(
            "Error inesperado al eliminar la especialidad"
        )
        return jsonify({
            "error": "Error al eliminar la especialidad"
        }), 500

    except Exception:
        current_app.logger.exception("Error al eliminar la especialidad")

        return jsonify({
            "error": "Error al eliminar la especialidad"
        }), 500
