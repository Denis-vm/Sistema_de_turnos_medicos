
from datetime import datetime
from flask import Blueprint, jsonify, request
from backend.validators.autenticacion_validador import validar_acceso

from backend.services.agenda_service import (
    listar_agendas,
    obtener_agenda_por_id,
    existe_consultorio,
    crear_agenda,
    hay_superposicion,
    modificar_agenda,
    validar_dia_semana,
    validar_horarios
)

from backend.services.medicos_service import obtener_medico_por_id


agenda_bp = Blueprint("agenda", __name__)


# GET /agenda
@agenda_bp.route("", methods=["GET"])
def obtener_agendas():
    agendas = listar_agendas()
    return jsonify(agendas), 200


# GET /agenda/{id}
@agenda_bp.route("/<int:id_agenda>", methods=["GET"])
def obtener_agenda(id_agenda):
    agenda = obtener_agenda_por_id(id_agenda)

    if agenda is None:
        return jsonify({"error": "Agenda no encontrada"}), 404

    return jsonify(agenda), 200



# POST /agenda
@agenda_bp.route("", methods=["POST"])
def registrar_agenda():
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
    
    datos = request.get_json(silent=True)

    if not isinstance(datos, dict):
        return jsonify({"error": "Debes enviar un JSON válido"}), 400

    campos = ["dia_semana", "hora_inicio", "hora_fin",
              "duracion_turno", "id_medico", "id_consultorio"]

    for campo in campos:
        if campo not in datos:
            return jsonify({"error": f"Falta el campo {campo}"}), 400

    # Comprobar que el dia de la semana sea valido
    if not validar_dia_semana(datos["dia_semana"]):
        return jsonify({"error": "Día de semana inválido"}), 400

    for campo in ["duracion_turno", "id_medico", "id_consultorio"]:
        if type(datos[campo]) is not int or datos[campo] < 1:
            return jsonify({"error": f"Valor inválido para {campo}"}), 400

    
    # Validar y preparar los horarios
    hora_inicio, hora_fin, error = validar_horarios(
        datos["hora_inicio"],
        datos["hora_fin"]
    )

    if error is not None:
        return jsonify({"error": error}), 400


    if obtener_medico_por_id(datos["id_medico"]) is None:
        return jsonify({"error": "Médico no encontrado o inactivo"}), 404

    if not existe_consultorio(datos["id_consultorio"]):
        return jsonify({"error": "Consultorio no encontrado"}), 404

    if hay_superposicion(
        datos["dia_semana"],
        hora_inicio,
        hora_fin,
        datos["id_medico"],
        datos["id_consultorio"]
    ):
        return jsonify({"error": "Existe una superposición de horarios"}), 409

    id_nuevo = crear_agenda(
        datos["dia_semana"],
        hora_inicio,
        hora_fin,
        datos["duracion_turno"],
        datos["id_medico"],
        datos["id_consultorio"]
    )

    return jsonify({
        "mensaje": "Agenda creada correctamente",
        "id": id_nuevo
    }), 201


# PATCH /agenda/{id}
@agenda_bp.route("/<int:id_agenda>", methods=["PATCH"])
def actualizar_agenda(id_agenda):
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
  
    datos = request.get_json(silent=True)

    if not isinstance(datos, dict) or not datos:
        return jsonify({"error": "Debes enviar datos para modificar"}), 400

    agenda_actual = obtener_agenda_por_id(id_agenda)

    if agenda_actual is None:
        return jsonify({"error": "Agenda no encontrada"}), 404

    campos = ["dia_semana", "hora_inicio", "hora_fin",
              "duracion_turno", "id_medico", "id_consultorio"]

    for campo in datos:
        if campo not in campos:
            return jsonify({"error": f"Campo no permitido: {campo}"}), 400

    # Validar el dia solo si se quiere modificar
    if "dia_semana" in datos:
        if not validar_dia_semana(datos["dia_semana"]):
            return jsonify({"error": "Día de semana inválido"}), 400

    # Validar los campos numericos
    for campo in ["duracion_turno", "id_medico", "id_consultorio"]:
        if campo in datos:
            if type(datos[campo]) is not int or datos[campo] < 1:
                return jsonify({"error": f"Valor inválido para {campo}"}), 400

    # Combinar los datos actuales con los nuevos
    dia = datos.get("dia_semana", agenda_actual["dia_semana"])
    inicio = datos.get("hora_inicio", agenda_actual["hora_inicio"][:5])
    fin = datos.get("hora_fin", agenda_actual["hora_fin"][:5])
    id_medico = datos.get("id_medico", agenda_actual["id_medico"])
    id_consultorio = datos.get("id_consultorio", agenda_actual["id_consultorio"])

    # Validar y preparar los horarios
    inicio, fin, error = validar_horarios(inicio, fin)

    if error is not None:
        return jsonify({"error": error}), 400

    # Actualizar solo los horarios enviados
    if "hora_inicio" in datos:
        datos["hora_inicio"] = inicio

    if "hora_fin" in datos:
        datos["hora_fin"] = fin

    # Comprobar médico y consultorio
    if obtener_medico_por_id(id_medico) is None:
        return jsonify({"error": "Médico no encontrado o inactivo"}), 404

    if not existe_consultorio(id_consultorio):
        return jsonify({"error": "Consultorio no encontrado"}), 404

    # Comprobar que no existan horarios superpuestos
    if hay_superposicion(dia, inicio, fin, id_medico, id_consultorio, id_agenda):
        return jsonify({"error": "Existe una superposición de horarios"}), 409

    modificar_agenda(id_agenda, datos)

    return jsonify({"mensaje": "Agenda actualizada correctamente"}), 200
