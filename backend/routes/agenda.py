from datetime import datetime
from flask import Blueprint, jsonify, request

from backend.services.agenda_service import (
    listar_agendas,
    obtener_agenda_por_id,
    existe_consultorio,
    crear_agenda,
    hay_superposicion,
    modificar_agenda,
    obtener_disponibilidad_medico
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
    datos = request.get_json(silent=True)

    if not isinstance(datos, dict):
        return jsonify({"error": "Debes enviar un JSON válido"}), 400

    campos = ["dia_semana", "hora_inicio", "hora_fin",
              "duracion_turno", "id_medico", "id_consultorio"]

    for campo in campos:
        if campo not in datos:
            return jsonify({"error": f"Falta el campo {campo}"}), 400

    dias_validos = ["Lunes", "Martes", "Miercoles", "Jueves",
                    "Viernes", "Sabado", "Domingo"]

    if datos["dia_semana"] not in dias_validos:
        return jsonify({"error": "Día de semana inválido"}), 400

    for campo in ["duracion_turno", "id_medico", "id_consultorio"]:
        if type(datos[campo]) is not int or datos[campo] < 1:
            return jsonify({"error": f"Valor inválido para {campo}"}), 400

    try:
        inicio = datetime.strptime(datos["hora_inicio"], "%H:%M")
        fin = datetime.strptime(datos["hora_fin"], "%H:%M")
    except (ValueError, TypeError):
        return jsonify({"error": "Horario inválido. Usar HH:MM"}), 400

    if inicio >= fin:
        return jsonify({"error": "La hora de inicio debe ser anterior a la de fin"}), 400

    hora_inicio = inicio.strftime("%H:%M:%S")
    hora_fin = fin.strftime("%H:%M:%S")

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

    # Validar el día de la semana
    dias_validos = ["Lunes", "Martes", "Miercoles", "Jueves",
                    "Viernes", "Sabado", "Domingo"]

    if "dia_semana" in datos:
        if datos["dia_semana"] not in dias_validos:
            return jsonify({"error": "Día de semana inválido"}), 400

    # Validar los campos numericos
    for campo in ["duracion_turno", "id_medico", "id_consultorio"]:
        if campo in datos:
            if type(datos[campo]) is not int or datos[campo] < 1:
                return jsonify({"error": f"Valor inválido para {campo}"}), 400

    # Validar los horarios recibidos
    for campo in ["hora_inicio", "hora_fin"]:
        if campo in datos:
            try:
                hora = datetime.strptime(datos[campo], "%H:%M")
                datos[campo] = hora.strftime("%H:%M:%S")
            except (ValueError, TypeError):
                return jsonify({"error": "Horario inválido. Usar HH:MM"}), 400

    # Combinar los datos actuales con los nuevos
    dia = datos.get("dia_semana", agenda_actual["dia_semana"])
    inicio = datos.get("hora_inicio", agenda_actual["hora_inicio"])
    fin = datos.get("hora_fin", agenda_actual["hora_fin"])
    id_medico = datos.get("id_medico", agenda_actual["id_medico"])
    id_consultorio = datos.get("id_consultorio", agenda_actual["id_consultorio"])

    if inicio >= fin:
        return jsonify({"error": "La hora de inicio debe ser anterior a la de fin"}), 400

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


#Consulta de disponibilidad de un médico para una fecha específica
@agenda_bp.route("/medico/<int:id_medico>/disponibilidad", methods=["GET"])
def consultar_disponibilidad(id_medico):

    fecha_texto = request.args.get("fecha")

    # Comprobamos que se haya enviado una fecha.
    if not fecha_texto:
        return jsonify({
            "error": "Tenés que indicar una fecha"
        }), 400

    # Comprobamos que tenga el formato correcto.
    try:
        fecha = datetime.strptime(fecha_texto, "%Y-%m-%d").date()
    except ValueError:
        return jsonify({
            "error": "La fecha debe tener el formato YYYY-MM-DD"
        }), 400

    try:
        horarios = obtener_disponibilidad_medico(id_medico, fecha)

        return jsonify({
            "id_medico": id_medico,
            "fecha": fecha_texto,
            "horarios_disponibles": horarios
        }), 200

    except Exception as e:
        return jsonify({
            "error": "Error al consultar la disponibilidad",
            "detalle": str(e)
        }), 500
