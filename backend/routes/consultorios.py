from flask import Blueprint, jsonify, request, current_app

from backend.services.consultorios_service import (
    obtener_todos_los_consultorios,
    obtener_consultorio_por_id,
    crear_consultorio,
    modificar_consultorio,
    eliminar_consultorio
)

from backend.validators.consultorios_validator import (
    validar_nuevo_consultorio,
    validar_modificar_consultorio
)

from backend.validators.permisos import requiere_personal_autorizado

consultorios_bp = Blueprint('consultorios', __name__)


# GET-OBTENER TODOS
@consultorios_bp.route('', methods=['GET'])
def get_consultorios():
    try:
        consultorios = obtener_todos_los_consultorios()
        return jsonify(consultorios), 200

    except Exception:
        current_app.logger.exception("Error al obtener consultorios")

        return jsonify({
            'error': 'Error al obtener consultorios'
        }), 500


# GET-OBTENER POR ID
@consultorios_bp.route('/<int:id_consultorio>',methods=['GET'])
def get_consultorio(id_consultorio):
    try:
        consultorio = obtener_consultorio_por_id(id_consultorio)

        if not consultorio:
            return jsonify({
                'error': 'El consultorio no existe'
            }), 404

        return jsonify(consultorio), 200

    except Exception:
        current_app.logger.exception("Error al obtener consultorio")

        return jsonify({
            'error': 'Error al obtener consultorio'
        }), 500


# POST-CREAR CONSULTORIO
@consultorios_bp.route('', methods=['POST'])
@requiere_personal_autorizado
def post_consultorio():

    data = request.get_json(silent=True)

    es_valido, error_msg = validar_nuevo_consultorio(data)

    if not es_valido:
        return jsonify({'error': error_msg}), 400

    try:
        nuevo_id = crear_consultorio(
            data['numero'],
            data['piso']
        )

        return jsonify({
            'mensaje': 'Consultorio creado correctamente',
            'id': nuevo_id
        }), 201

    except ValueError as e:
        return jsonify({"error": str(e)}), 409

    except Exception:
        current_app.logger.exception("Error al crear consultorio")

        return jsonify({
            'error': 'Error al crear consultorio'
        }), 500


# PUT-MODIFICAR CONSULTORIO
@consultorios_bp.route('/<int:id_consultorio>',methods=['PUT'])
@requiere_personal_autorizado
def put_consultorio(id_consultorio):

    data = request.get_json(silent=True)

    es_valido, error_msg = validar_modificar_consultorio(data)

    if not es_valido:
        return jsonify({'error': error_msg}), 400

    try:
        modificar_consultorio(
            id_consultorio,
            data['numero'],
            data['piso']
        )

        return jsonify({
            'mensaje': 'Consultorio modificado correctamente'
        }), 200

    except LookupError as e:
        return jsonify({"error": str(e)}), 404

    except ValueError as e:
        return jsonify({'error': str(e)}), 409

    except Exception:
        current_app.logger.exception("Error al modificar consultorio")

        return jsonify({
            'error': 'Error al modificar consultorio'
        }), 500


# DELETE-ELIMINAR CONSULTORIO
@consultorios_bp.route('/<int:id_consultorio>',methods=['DELETE'])
@requiere_personal_autorizado
def delete_consultorio(id_consultorio):

    try:
        eliminar_consultorio(id_consultorio)

        return jsonify({
            'mensaje': 'Consultorio eliminado correctamente'
        }), 200

    except LookupError as e:
        return jsonify({"error": str(e)}), 404

    except ValueError as e:
        return jsonify({'error': str(e)}), 409

    except Exception:
        current_app.logger.exception("Error al eliminar consultorio")

        return jsonify({
            'error': 'Error al eliminar consultorio'
        }), 500
