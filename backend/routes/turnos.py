from flask import Blueprint, jsonify, request

from backend.services.turnos_service import (
    obtener_todos_los_turnos,
    obtener_turno_por_id,
    crear_turno,
    cancelar_turno,
    cambiar_estado_turno,
    realizar_checkin
)

from backend.validators.turnos_validator import (
    validar_nuevo_turno,
    validar_estado_turno,
    validar_codigo_checkin
)
from backend.validators.autenticacion_validador import validar_acceso

# BLUEPRINT DE TURNOS

turnos_bp = Blueprint('turnos', __name__)


# Comprobar autenticacion de usuario interno
def comprobar_autenticacion():

    contenido, error, tipo_error = validar_acceso(
        request.headers.get("Authorization", "")
    )

    if error is not None:

        if tipo_error == "configuracion":
            return jsonify({
                "error": "Error de autenticación"
            }), 500

        return jsonify({
            "error": "Token inválido o no proporcionado"
        }), 401

    return None


# OBTENER TODOS LOS TURNOS

@turnos_bp.route('/turnos', methods=['GET'])
def get_turnos():

    respuesta_auth = comprobar_autenticacion()

    if respuesta_auth is not None:
        return respuesta_auth


    try:
        turnos = obtener_todos_los_turnos()

        return jsonify(turnos), 200

    except Exception as e:
        return jsonify({
            'error': 'Error al obtener los turnos',
            'detalle': str(e)
        }), 500


# OBTENER UN TURNO POR ID

@turnos_bp.route('/turnos/<int:id_turno>', methods=['GET'])
def get_turno(id_turno):

    respuesta_auth = comprobar_autenticacion()

    if respuesta_auth is not None:
        return respuesta_auth


    try:
        turno = obtener_turno_por_id(id_turno)

        if not turno:
            return jsonify({
                'error': 'El turno no existe'
            }), 404

        return jsonify(turno), 200

    except Exception as e:
        return jsonify({
            'error': 'Error al obtener el turno',
            'detalle': str(e)
        }), 500


# CREAR UN TURNO

@turnos_bp.route('/turnos', methods=['POST'])
def post_turno():

    respuesta_auth = comprobar_autenticacion()

    if respuesta_auth is not None:
        return respuesta_auth


    data = request.get_json()

    es_valido, error_msg = validar_nuevo_turno(data)

    if not es_valido:
        return jsonify({
            'error': error_msg
        }), 400

    try:
        nuevo_id = crear_turno(data)

        return jsonify({
            'mensaje': 'Turno creado correctamente',
            'id': nuevo_id
        }), 201

    except Exception as e:
        return jsonify({
            'error': 'Error al crear el turno',
            'detalle': str(e)
        }), 500


# CANCELAR UN TURNO

@turnos_bp.route('/turnos/<int:id_turno>', methods=['DELETE'])
def delete_turno(id_turno):

    respuesta_auth = comprobar_autenticacion()

    if respuesta_auth is not None:
        return respuesta_auth


    try:
        cancelar_turno(id_turno)

        return jsonify({
            'mensaje': 'Turno cancelado correctamente'
        }), 200

    except ValueError as e:
        return jsonify({
            'error': str(e)
        }), 404

    except Exception as e:
        return jsonify({
            'error': 'Error al cancelar el turno',
            'detalle': str(e)
        }), 500


# CAMBIAR ESTADO DEL TURNO

@turnos_bp.route('/turnos/<int:id_turno>/estado', methods=['PATCH'])
def patch_estado_turno(id_turno):

    respuesta_auth = comprobar_autenticacion()

    if respuesta_auth is not None:
        return respuesta_auth


    data = request.get_json()

    es_valido, error_msg = validar_estado_turno(data)

    if not es_valido:
        return jsonify({
            'error': error_msg
        }), 400

    try:
        cambiar_estado_turno(
            id_turno,
            data['estado']
        )

        return jsonify({
            'mensaje': 'Estado del turno actualizado correctamente'
        }), 200

    except ValueError as e:
        return jsonify({
            'error': str(e)
        }), 404

    except Exception as e:
        return jsonify({
            'error': 'Error al actualizar el estado',
            'detalle': str(e)
        }), 500


# CHECK-IN MEDIANTE CÓDIGO

@turnos_bp.route('/turnos/<int:id_turno>/check-in', methods=['POST'])
def post_checkin(id_turno):

    respuesta_auth = comprobar_autenticacion()

    if respuesta_auth is not None:
        return respuesta_auth


    data = request.get_json()

    es_valido, error_msg = validar_codigo_checkin(data)

    if not es_valido:
        return jsonify({
            'error': error_msg
        }), 400

    try:
        realizar_checkin(
            id_turno,
            data['codigo']
        )

        return jsonify({
            'mensaje': 'Check-in realizado correctamente'
        }), 200

    except ValueError as e:
        return jsonify({
            'error': str(e)
        }), 400

    except Exception as e:
        return jsonify({
            'error': 'Error al realizar el check-in',
            'detalle': str(e)
        }), 500
