from datetime import date, datetime
from flask import Blueprint, jsonify, request

from backend.services.agenda_service import (
    listar_agendas,
    obtener_agenda_por_id,
    existe_consultorio,
    crear_agenda,
    hay_superposicion,
    modificar_agenda,
    obtener_disponibilidad_medico,
    obtener_disponibilidad_medico_rango
)

from backend.services.medicos_service import obtener_medico_por_id


agenda_bp = Blueprint("agenda", __name__)


# Formato que vamos a utilizar para las fechas y horas.
FORMATO_FECHA_HORA = "%Y-%m-%d %H:%M:%S"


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

    # Comprobar que estén todos los campos obligatorios.
    campos = [
        "fecha_hora_inicio",
        "fecha_hora_fin",
        "duracion_turno",
        "id_medico",
        "id_consultorio"
    ]

    for campo in campos:
        if campo not in datos:
            return jsonify({"error": f"Falta el campo {campo}"}), 400

    # Validar los campos numéricos.
    for campo in ["duracion_turno", "id_medico", "id_consultorio"]:
        if type(datos[campo]) is not int or datos[campo] < 1:
            return jsonify({"error": f"Valor inválido para {campo}"}), 400

    # Validar las fechas y horas.
    try:
        inicio = datetime.strptime(
            datos["fecha_hora_inicio"],
            FORMATO_FECHA_HORA
        )

        fin = datetime.strptime(
            datos["fecha_hora_fin"],
            FORMATO_FECHA_HORA
        )

    except (ValueError, TypeError):
        return jsonify({
            "error": "Fecha u horario inválido. Usar YYYY-MM-DD HH:MM:SS"
        }), 400

    if inicio >= fin:
        return jsonify({
            "error": "La fecha y hora de inicio debe ser anterior al final"
        }), 400

    # Comprobar que el médico exista.
    if obtener_medico_por_id(datos["id_medico"]) is None:
        return jsonify({
            "error": "Médico no encontrado o inactivo"
        }), 404

    # Comprobar que el consultorio exista.
    if not existe_consultorio(datos["id_consultorio"]):
        return jsonify({
            "error": "Consultorio no encontrado"
        }), 404

    # Comprobar que no existan horarios superpuestos.
    if hay_superposicion(
        datos["fecha_hora_inicio"],
        datos["fecha_hora_fin"],
        datos["id_medico"],
        datos["id_consultorio"]
    ):
        return jsonify({
            "error": "Existe una superposición de horarios"
        }), 409

    # Crear la agenda.
    id_nuevo = crear_agenda(
        datos["fecha_hora_inicio"],
        datos["fecha_hora_fin"],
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
        return jsonify({
            "error": "Debes enviar datos para modificar"
        }), 400

    # Comprobar que la agenda exista.
    agenda_actual = obtener_agenda_por_id(id_agenda)

    if agenda_actual is None:
        return jsonify({"error": "Agenda no encontrada"}), 404

    # Campos que se pueden modificar.
    campos = [
        "fecha_hora_inicio",
        "fecha_hora_fin",
        "duracion_turno",
        "id_medico",
        "id_consultorio"
    ]

    for campo in datos:
        if campo not in campos:
            return jsonify({
                "error": f"Campo no permitido: {campo}"
            }), 400

    # Validar campos numéricos.
    for campo in ["duracion_turno", "id_medico", "id_consultorio"]:
        if campo in datos:
            if type(datos[campo]) is not int or datos[campo] < 1:
                return jsonify({
                    "error": f"Valor inválido para {campo}"
                }), 400

    # Combinar los datos actuales con los nuevos.
    inicio_texto = datos.get(
        "fecha_hora_inicio",
        agenda_actual["fecha_hora_inicio"]
    )

    fin_texto = datos.get(
        "fecha_hora_fin",
        agenda_actual["fecha_hora_fin"]
    )

    id_medico = datos.get(
        "id_medico",
        agenda_actual["id_medico"]
    )

    id_consultorio = datos.get(
        "id_consultorio",
        agenda_actual["id_consultorio"]
    )

    # Validar las fechas completas.
    try:
        inicio = datetime.strptime(inicio_texto, FORMATO_FECHA_HORA)
        fin = datetime.strptime(fin_texto, FORMATO_FECHA_HORA)

    except (ValueError, TypeError):
        return jsonify({
            "error": "Fecha u horario inválido. Usar YYYY-MM-DD HH:MM:SS"
        }), 400

    if inicio >= fin:
        return jsonify({
            "error": "La fecha y hora de inicio debe ser anterior al final"
        }), 400

    # Normalizar los valores recibidos.
    if "fecha_hora_inicio" in datos:
        datos["fecha_hora_inicio"] = inicio.strftime(FORMATO_FECHA_HORA)

    if "fecha_hora_fin" in datos:
        datos["fecha_hora_fin"] = fin.strftime(FORMATO_FECHA_HORA)

    # Comprobar que el médico exista.
    if obtener_medico_por_id(id_medico) is None:
        return jsonify({
            "error": "Médico no encontrado o inactivo"
        }), 404

    # Comprobar que el consultorio exista.
    if not existe_consultorio(id_consultorio):
        return jsonify({
            "error": "Consultorio no encontrado"
        }), 404

    # Comprobar superposiciones, excluyendo la agenda actual.
    if hay_superposicion(
        inicio_texto,
        fin_texto,
        id_medico,
        id_consultorio,
        id_agenda
    ):
        return jsonify({
            "error": "Existe una superposición de horarios"
        }), 409

    modificar_agenda(id_agenda, datos)

    return jsonify({
        "mensaje": "Agenda actualizada correctamente"
    }), 200


# GET /agenda/medico/{id_medico}/disponibilidad?fecha=YYYY-MM-DD
@agenda_bp.route("/medico/<int:id_medico>/disponibilidad", methods=["GET"])
def consultar_disponibilidad(id_medico):

    fecha_texto = request.args.get("fecha")

    if not fecha_texto:
        return jsonify({
            "error": "Tenés que indicar una fecha"
        }), 400

    try:
        fecha = datetime.strptime(
            fecha_texto,
            "%Y-%m-%d"
        ).date()

    except ValueError:
        return jsonify({
            "error": "La fecha debe tener el formato YYYY-MM-DD"
        }), 400

    if obtener_medico_por_id(id_medico) is None:
        return jsonify({
            "error": "Médico no encontrado o inactivo"
        }), 404

    try:
        horarios = obtener_disponibilidad_medico(id_medico, fecha)

        return jsonify({
            "id_medico": id_medico,
            "fecha": fecha_texto,
            "horarios_disponibles": horarios
        }), 200

    except Exception as error:
        return jsonify({
            "error": "Error al consultar la disponibilidad",
            "detalle": str(error)
        }), 500


# GET /agenda/medico/{id_medico}/disponibilidad/rango
@agenda_bp.route(
    "/medico/<int:id_medico>/disponibilidad/rango",
    methods=["GET"]
)
def consultar_disponibilidad_rango(id_medico):

    if obtener_medico_por_id(id_medico) is None:
        return jsonify({
            "error": "Médico no encontrado o inactivo"
        }), 404

    try:
        fecha_inicio = date.today()

        dias = obtener_disponibilidad_medico_rango(
            id_medico,
            fecha_inicio,
            cantidad_dias=14
        )

        return jsonify({
            "id_medico": id_medico,
            "dias_disponibles": dias
        }), 200

    except Exception as error:
        return jsonify({
            "error": "Error al consultar la disponibilidad",
            "detalle": str(error)
        }), 500
