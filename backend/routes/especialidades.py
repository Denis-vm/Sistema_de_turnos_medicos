from flask import Blueprint, jsonify, request
from backend.services.especialidades_service import (obtener_todas_las_especialidades,crear_especialidad)

from backend.validators.especialidades_validator import (validar_nueva_especialidad)

# BLUEPRINT DE ESPECIALIDADES
 
especialidades_bp = Blueprint('especialidades', __name__)

# OBTENER TODAS LAS ESPECIALIDADES 
 
@especialidades_bp.route('/especialidades', methods=['GET'])
def get_especialidades():
    try:
        especialidades = obtener_todas_las_especialidades()

        return jsonify(especialidades), 200

    except Exception as e:
        return jsonify({
            'error': 'Error al obtener especialidades',
            'detalle': str(e)
        }), 500

# CREAR UNA ESPECIALIDAD 
 
@especialidades_bp.route('/especialidades', methods=['POST'])
def post_especialidad():

    data = request.get_json()

    # validacion de los datos recibidos
    es_valido, error_msg = validar_nueva_especialidad(data)

    if not es_valido:
        return jsonify({
            'error': error_msg
        }), 400

    # invocacion al servicio
    try:
        nuevo_id = crear_especialidad(
            data['nombre'],
            data.get('descripcion', '')
        )

        return jsonify({
            'mensaje': 'Especialidad creada correctamente',
            'id': nuevo_id
        }), 201

    except Exception as e:
        return jsonify({
            'error': 'Error al guardar la especialidad',
            'detalle': str(e)
        }), 500
