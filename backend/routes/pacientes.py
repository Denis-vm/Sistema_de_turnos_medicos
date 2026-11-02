from flask import Blueprint, jsonify
from backend.services.pacientes import (
    listar_pacientes,
    buscar_paciente_por_id,
    buscar_paciente_por_dni,
)

pacientes_bp = Blueprint("pacientes", __name__)

@pacientes_bp.route("/", methods=["GET"])
def obtener_pacientes():
    pacientes = listar_pacientes()
    if pacientes is None:
        return jsonify({"mensaje": "Error al obtener la lista de pacientes"}), 500
    if not pacientes:
        return jsonify({"mensaje": "No se encontraron pacientes"}), 404
    return jsonify(pacientes), 200

@pacientes_bp.route("/<int:id>", methods=["GET"])
def obtener_paciente_por_id(id):
    paciente = buscar_paciente_por_id(id)
    if paciente is None:
        return jsonify({"mensaje": "Paciente no encontrado"}), 404
    return jsonify(paciente), 200

@pacientes_bp.route("/dni/<string:dni>", methods=["GET"])
def obtener_paciente_por_dni(dni):
    paciente = buscar_paciente_por_dni(dni)
    if paciente is None:
        return jsonify({"mensaje": "Paciente no encontrado"}), 404
    return jsonify(paciente), 200