from flask import Blueprint, jsonify, request
import traceback
from backend.services.turnos_service import (
    obtener_todos_los_turnos,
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

from backend.validators.autenticacion_validador import validar_acceso


# BLUEPRINT DE TURNOS
turnos_bp = Blueprint('turnos', __name__)


# COMPROBAR AUTENTICACIÓN DE USUARIO INTERNO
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
@turnos_bp.route('', methods=['GET'])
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
@turnos_bp.route('/<int:id_turno>', methods=['GET'])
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

        except Exception as error:
            print(f'Error al enviar el correo: {error}')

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
        print(f"ERROR DE VALIDACION AL CREAR TURNO: {e}")
        traceback.print_exc()

        return jsonify({
            'error': str(e)
        }), 400

    except Exception as e:
        print(f'Error al crear el turno: {e}')
        traceback.print_exc()

        return jsonify({
            'error': 'Error interno al crear el turno',
            'detalle': str(e)
        }), 500


# CANCELAR UN TURNO
@turnos_bp.route('/<int:id_turno>', methods=['DELETE'])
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
@turnos_bp.route('/<int:id_turno>/estado', methods=['PATCH'])
def patch_estado_turno(id_turno):

    respuesta_auth = comprobar_autenticacion()

    if respuesta_auth is not None:
        return respuesta_auth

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

    except Exception as e:
        return jsonify({
            'error': 'Error al actualizar el estado',
            'detalle': str(e)
        }), 500


# CHECK-IN MEDIANTE CÓDIGO
@turnos_bp.route('/<int:id_turno>/check-in', methods=['POST'])
def post_checkin(id_turno):

    respuesta_auth = comprobar_autenticacion()

    if respuesta_auth is not None:
        return respuesta_auth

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

@turnos_bp.route('/gestionar', methods=['POST'])
def gestionar_turno_publico():
    try:
        data = request.get_json()

        if not data:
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
        traceback.print_exc()
        return jsonify({
            'error': 'Ocurrió un error al gestionar el turno.'
        }), 500


# CHECK-IN AUTOMÁTICO MEDIANTE QR
@turnos_bp.route('/check-in-qr', methods=['POST'])
def post_checkin_qr():

    respuesta_auth = comprobar_autenticacion()

    if respuesta_auth is not None:
        return respuesta_auth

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
        traceback.print_exc()

        return jsonify({
            'error': 'Error al registrar la llegada.'
        }), 500
