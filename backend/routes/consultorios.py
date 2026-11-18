from flask import Blueprint, jsonify, request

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

from backend.validators.autenticacion_validador import validar_acceso

consultorios_bp = Blueprint('consultorios', __name__)


# GET-OBTENER TODOS
@consultorios_bp.route('/consultorios', methods=['GET'])
def get_consultorios():
    try:
        consultorios = obtener_todos_los_consultorios()
        return jsonify(consultorios), 200

    except Exception as e:
        return jsonify({
            'error': 'Error al obtener consultorios',
            'detalle': str(e)
        }), 500


# GET-OBTENER POR ID
@consultorios_bp.route(
    '/consultorios/<int:id_consultorio>',
    methods=['GET']
)
def get_consultorio(id_consultorio):
    try:
        consultorio = obtener_consultorio_por_id(id_consultorio)

        if not consultorio:
            return jsonify({
                'error': 'El consultorio no existe'
            }), 404

        return jsonify(consultorio), 200

    except Exception as e:
        return jsonify({
            'error': 'Error al obtener consultorio',
            'detalle': str(e)
        }), 500


# POST-CREAR CONSULTORIO
@consultorios_bp.route('/consultorios', methods=['POST'])
def post_consultorio():

    # Comprobar que el usuario este autenticado
    contenido, error, tipo_error = validar_acceso(
        request.headers.get("Authorization", "")
    )

    if error is not None:

        if tipo_error == "configuracion":
            return jsonify({"error": "Error de autenticación"}), 500

        return jsonify({
            "error": "Token inválido o no proporcionado"
        }), 401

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

    except Exception as e:
        return jsonify({
            'error': 'Error al crear consultorio',
            'detalle': str(e)
        }), 500


# PUT-MODIFICAR CONSULTORIO
@consultorios_bp.route(
    '/consultorios/<int:id_consultorio>',
    methods=['PUT']
)
def put_consultorio(id_consultorio):

    # Comprobar que el usuario este autenticado
    contenido, error, tipo_error = validar_acceso(
        request.headers.get("Authorization", "")
    )

    if error is not None:

        if tipo_error == "configuracion":
            return jsonify({"error": "Error de autenticación"}), 500

        return jsonify({
            "error": "Token inválido o no proporcionado"
        }), 401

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

    except ValueError as e:
        return jsonify({'error': str(e)}), 404

    except Exception as e:
        return jsonify({
            'error': 'Error al modificar consultorio',
            'detalle': str(e)
        }), 500


# DELETE-ELIMINAR CONSULTORIO
@consultorios_bp.route(
    '/consultorios/<int:id_consultorio>',
    methods=['DELETE']
)
def delete_consultorio(id_consultorio):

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

    try:
        eliminar_consultorio(id_consultorio)

        return jsonify({
            'mensaje': 'Consultorio eliminado correctamente'
        }), 200

    except ValueError as e:
        mensaje = str(e)
        codigo = 404 if mensaje == "El consultorio no existe." else 409
        return jsonify({'error': mensaje}), codigo

    except Exception as e:
        return jsonify({
            'error': 'Error al eliminar consultorio',
            'detalle': str(e)
        }), 500
