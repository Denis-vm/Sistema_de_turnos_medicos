from datetime import date, datetime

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
    validar_horarios,
    obtener_disponibilidad_medico,
    obtener_disponibilidad_medico_rango
)

from backend.services.medicos_service import obtener_medico_por_id


agenda_bp = Blueprint("agenda", __name__)


# COMPROBAR AUTENTICACIÓN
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


# GET /agenda
@agenda_bp.route("", methods=["GET"])
def obtener_agendas():

    respuesta_auth = comprobar_autenticacion()

    if respuesta_auth is not None:
        return respuesta_auth

    try:
        agendas = listar_agendas()
        return jsonify(agendas), 200

    except Exception as e:
        return jsonify({
            "error": "Error al obtener las agendas",
            "detalle": str(e)
        }), 500


# GET /agenda/{id}
@agenda_bp.route("/<int:id_agenda>", methods=["GET"])
def obtener_agenda(id_agenda):

    respuesta_auth = comprobar_autenticacion()

    if respuesta_auth is not None:
        return respuesta_auth

    try:
        agenda = obtener_agenda_por_id(id_agenda)

        if agenda is None:
            return jsonify({
                "error": "Agenda no encontrada"
            }), 404

        return jsonify(agenda), 200

    except Exception as e:
        return jsonify({
            "error": "Error al obtener la agenda",
            "detalle": str(e)
        }), 500


# POST /agenda
@agenda_bp.route("", methods=["POST"])
def registrar_agenda():

    respuesta_auth = comprobar_autenticacion()

    if respuesta_auth is not None:
        return respuesta_auth

    datos = request.get_json(silent=True)

    if not isinstance(datos, dict):
        return jsonify({
            "error": "Debes enviar un JSON válido"
        }), 400

    campos_obligatorios = [
        "dia_semana",
        "hora_inicio",
        "hora_fin",
        "duracion_turno",
        "id_medico",
        "id_consultorio"
    ]

    for campo in campos_obligatorios:
        if campo not in datos:
            return jsonify({
                "error": f"Falta el campo {campo}"
            }), 400

    # Validar el día.
    if not validar_dia_semana(datos["dia_semana"]):
        return jsonify({
            "error": "Día de semana inválido"
        }), 400

    # Validar los horarios.
    hora_inicio, hora_fin, error = validar_horarios(
        datos["hora_inicio"],
        datos["hora_fin"]
    )

    if error is not None:
        return jsonify({
            "error": error
        }), 400

    # Validar los campos numéricos.
    for campo in ["duracion_turno", "id_medico", "id_consultorio"]:
        if type(datos[campo]) is not int or datos[campo] < 1:
            return jsonify({
                "error": f"Valor inválido para {campo}"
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

    # Comprobar que no haya superposición.
    if hay_superposicion(
        datos["dia_semana"],
        hora_inicio,
        hora_fin,
        datos["id_medico"],
        datos["id_consultorio"]
    ):
        return jsonify({
            "error": "Existe una superposición de horarios"
        }), 409

    try:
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

    except Exception as e:
        return jsonify({
            "error": "Error al crear la agenda",
            "detalle": str(e)
        }), 500


# PATCH /agenda/{id}
@agenda_bp.route("/<int:id_agenda>", methods=["PATCH"])
def actualizar_agenda(id_agenda):

    respuesta_auth = comprobar_autenticacion()

    if respuesta_auth is not None:
        return respuesta_auth

    datos = request.get_json(silent=True)

    if not isinstance(datos, dict) or not datos:
        return jsonify({
            "error": "Debes enviar datos para modificar"
        }), 400

    try:
        agenda_actual = obtener_agenda_por_id(id_agenda)

        if agenda_actual is None:
            return jsonify({
                "error": "Agenda no encontrada"
            }), 404

        campos_permitidos = [
            "dia_semana",
            "hora_inicio",
            "hora_fin",
            "duracion_turno",
            "id_medico",
            "id_consultorio"
        ]

        for campo in datos:
            if campo not in campos_permitidos:
                return jsonify({
                    "error": f"Campo no permitido: {campo}"
                }), 400

        # Combinar los valores actuales con los nuevos.
        dia = datos.get("dia_semana", agenda_actual["dia_semana"])
        inicio = datos.get("hora_inicio", agenda_actual["hora_inicio"][:5])
        fin = datos.get("hora_fin", agenda_actual["hora_fin"][:5])

        duracion = datos.get(
            "duracion_turno",
            agenda_actual["duracion_turno"]
        )

        id_medico = datos.get(
            "id_medico",
            agenda_actual["id_medico"]
        )

        id_consultorio = datos.get(
            "id_consultorio",
            agenda_actual["id_consultorio"]
        )

        # Validar el día.
        if not validar_dia_semana(dia):
            return jsonify({
                "error": "Día de semana inválido"
            }), 400

        # Validar los horarios.
        inicio, fin, error = validar_horarios(inicio, fin)

        if error is not None:
            return jsonify({
                "error": error
            }), 400

        # Validar los números.
        for campo, valor in [
            ("duracion_turno", duracion),
            ("id_medico", id_medico),
            ("id_consultorio", id_consultorio)
        ]:
            if type(valor) is not int or valor < 1:
                return jsonify({
                    "error": f"Valor inválido para {campo}"
                }), 400

        # Comprobar médico y consultorio.
        if obtener_medico_por_id(id_medico) is None:
            return jsonify({
                "error": "Médico no encontrado o inactivo"
            }), 404

        if not existe_consultorio(id_consultorio):
            return jsonify({
                "error": "Consultorio no encontrado"
            }), 404

        # Comprobar superposiciones excluyendo la agenda actual.
        if hay_superposicion(
            dia,
            inicio,
            fin,
            id_medico,
            id_consultorio,
            id_agenda
        ):
            return jsonify({
                "error": "Existe una superposición de horarios"
            }), 409

        datos_actualizados = {
            "dia_semana": dia,
            "hora_inicio": inicio,
            "hora_fin": fin,
            "duracion_turno": duracion,
            "id_medico": id_medico,
            "id_consultorio": id_consultorio
        }

        modificar_agenda(id_agenda, datos_actualizados)

        return jsonify({
            "mensaje": "Agenda actualizada correctamente"
        }), 200

    except Exception as e:
        return jsonify({
            "error": "Error al actualizar la agenda",
            "detalle": str(e)
        }), 500


# GET /agenda/medico/{id_medico}/disponibilidad?fecha=YYYY-MM-DD
# Esta ruta es pública para permitir las reservas de pacientes.
@agenda_bp.route(
    "/medico/<int:id_medico>/disponibilidad",
    methods=["GET"]
)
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

    except Exception as e:
        return jsonify({
            "error": "Error al consultar la disponibilidad",
            "detalle": str(e)
        }), 500


# GET /agenda/medico/{id_medico}/disponibilidad/rango
# Esta ruta también es pública.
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

    except Exception as e:
        return jsonify({
            "error": "Error al consultar la disponibilidad",
            "detalle": str(e)
        }), 500
