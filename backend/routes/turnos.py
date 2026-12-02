from flask import Blueprint, jsonify, request, current_app
from backend.services.turnos_service import (
    obtener_todos_los_turnos,
    obtener_turnos_por_medico,
    obtener_turno_por_id,
    crear_turno,
    enviar_confirmacion_turno,
    cancelar_turno,
    cambiar_estado_turno,
    realizar_checkin,
    realizar_checkin_por_codigo,
    gestionar_turno
)

from backend.validators.turnos_validator import (
    validar_nuevo_turno,
    validar_estado_turno,
    validar_codigo_checkin
)

from backend.validators.permisos import requiere_personal_autorizado


# BLUEPRINT DE TURNOS
turnos_bp = Blueprint('turnos', __name__)

# OBTENER TODOS LOS TURNOS
@turnos_bp.route('', methods=['GET'])
@requiere_personal_autorizado
def get_turnos():

    try:
        turnos = obtener_todos_los_turnos()
        return jsonify(turnos), 200

    except Exception:
        current_app.logger.exception("Error al obtener los turnos")

        return jsonify({
            'error': 'Error al obtener los turnos'
        }), 500

# OBTENER LOS TURNOS DE UN MÉDICO
@turnos_bp.route('/medico/<int:id_medico>', methods=['GET'])
@requiere_personal_autorizado
def get_turnos_por_medico(id_medico):

    try:
        turnos = obtener_turnos_por_medico(id_medico)
        return jsonify(turnos), 200

    except Exception:
        current_app.logger.exception("Error al obtener los turnos del médico")

        return jsonify({
            'error': 'Error al obtener los turnos del médico'
        }), 500

# OBTENER UN TURNO POR ID
@turnos_bp.route('/<int:id_turno>', methods=['GET'])
@requiere_personal_autorizado
def get_turno(id_turno):

    try:
        turno = obtener_turno_por_id(id_turno)

        if not turno:
            return jsonify({
                'error': 'El turno no existe'
            }), 404

        return jsonify(turno), 200

    except Exception:
        current_app.logger.exception("Error al obtener el turno")

        return jsonify({
            'error': 'Error al obtener el turno'
        }), 500


# CREAR UN TURNO
# Esta ruta es pública porque los pacientes no necesitan iniciar sesión.
@turnos_bp.route('', methods=['POST'])
def post_turno():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            'error': 'Se deben enviar los datos del turno en formato JSON'
        }), 400

    es_valido, error_msg = validar_nuevo_turno(data)

    if not es_valido:
        return jsonify({
            'error': error_msg
        }), 400

    try:
        nuevo_id = crear_turno(data)

        # Intentar enviar el correo sin perder la reserva si falla.
        try:
            enviar_confirmacion_turno(nuevo_id)

            correo_enviado = True
            mensaje_correo = 'Correo de confirmación enviado correctamente.'

        except Exception:
            current_app.logger.exception(
                "Error al enviar el correo de confirmación del turno"
            )

            correo_enviado = False
            mensaje_correo = (
                'El turno fue reservado, pero no se pudo enviar '
                'el correo de confirmación.'
            )

        # Obtener los datos del turno recién creado.
        turno = obtener_turno_por_id(nuevo_id)

        return jsonify({
            'mensaje': 'Turno reservado correctamente',
            'id': nuevo_id,
            'turno': turno,
            'correo_enviado': correo_enviado,
            'mensaje_correo': mensaje_correo
        }), 201

    except ValueError as e:
        return jsonify({
            'error': str(e)
        }), 400

    except Exception:
        current_app.logger.exception("Error al crear el turno")

        return jsonify({
            'error': 'Error interno al crear el turno'
        }), 500


# CANCELAR UN TURNO DESDE ADMINISTRACION
@turnos_bp.route('/<int:id_turno>', methods=['DELETE'])
@requiere_personal_autorizado
def delete_turno(id_turno):

    try:
        cancelar_turno(id_turno)

        return jsonify({
            'mensaje': 'Turno cancelado correctamente'
        }), 200

    except ValueError as e:
        return jsonify({
            'error': str(e)
        }), 404

    except Exception:
        current_app.logger.exception("Error al cancelar el turno")

        return jsonify({
            'error': 'Error al cancelar el turno'
        }), 500


# CAMBIAR ESTADO DEL TURNO
@turnos_bp.route('/<int:id_turno>/estado', methods=['PATCH'])
@requiere_personal_autorizado
def patch_estado_turno(id_turno):

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            'error': 'Se deben enviar los datos en formato JSON'
        }), 400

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

    except Exception:
        current_app.logger.exception("Error al actualizar el estado del turno")

        return jsonify({
            'error': 'Error al actualizar el estado'
        }), 500


# CHECK-IN MEDIANTE CÓDIGO
@turnos_bp.route('/<int:id_turno>/check-in', methods=['POST'])
@requiere_personal_autorizado
def post_checkin(id_turno):

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            'error': 'Se deben enviar los datos en formato JSON'
        }), 400

    es_valido, error_msg = validar_codigo_checkin(data)

    if not es_valido:
        return jsonify({
            'error': error_msg
        }), 400

    try:
        resultado = realizar_checkin(
            id_turno,
            data['codigo']
        )

        return jsonify({
            'mensaje': 'Check-in realizado correctamente.',
            'turno': resultado
        }), 200

    except ValueError as e:
        return jsonify({
            'error': str(e)
        }), 400

    except Exception:
        current_app.logger.exception("Error al realizar el check-in")

        return jsonify({
            'error': 'Error al realizar el check-in'
        }), 500

@turnos_bp.route('/gestionar', methods=['POST'])
def gestionar_turno_publico():
    try:
        data = request.get_json(silent=True)

        if not isinstance(data, dict) or not data:
            return jsonify({
                'error': 'Se deben enviar los datos en formato JSON.'
            }), 400

        token = data.get('token')
        accion = data.get('accion')

        if not token or not accion:
            return jsonify({
                'error': 'Faltan el token o la acción.'
            }), 400

        resultado = gestionar_turno(token, accion)

        return jsonify({
            'mensaje': 'El turno fue actualizado correctamente.',
            'id': resultado['id'],
            'estado': resultado['estado']
        }), 200

    except ValueError as e:
        return jsonify({
            'error': str(e)
        }), 400

    except Exception:
        current_app.logger.exception("Error al gestionar el turno público")

        return jsonify({
            'error': 'Ocurrió un error al gestionar el turno.'
        }), 500


# CHECK-IN AUTOMÁTICO MEDIANTE QR
@turnos_bp.route('/check-in-qr', methods=['POST'])
@requiere_personal_autorizado
def post_checkin_qr():

    data = request.get_json(silent=True)

    es_valido, error_msg = validar_codigo_checkin(data)

    if not es_valido:
        return jsonify({
            'error': error_msg
        }), 400

    try:
        resultado = realizar_checkin_por_codigo(
            data['codigo'].strip()
        )

        return jsonify({
            'mensaje': 'Llegada registrada correctamente.',
            'turno': resultado
        }), 200

    except ValueError as e:
        return jsonify({
            'error': str(e)
        }), 400

    except Exception:
        current_app.logger.exception("Error al registrar la llegada por QR")

        return jsonify({
            'error': 'Error al registrar la llegada.'
        }), 500

