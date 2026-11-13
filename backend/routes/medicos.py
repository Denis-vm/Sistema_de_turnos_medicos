from flask import Blueprint, jsonify, request
from backend.services.medicos_service import listar_medicos, obtener_medico_por_id, crear_medico, modificar_medico, eliminar_medico, listar_medicos_por_especialidad, obtener_agenda_medico
medicos_bp = Blueprint("medicos", __name__)

@medicos_bp.route("", methods=["GET"])
def obtener_medicos():
    medicos = listar_medicos()
    return jsonify(medicos), 200


@medicos_bp.route("/<int:id_medico>", methods=["GET"])
def obtener_medico(id_medico):
    medico = obtener_medico_por_id(id_medico)

    if medico is None:
        return jsonify({"error": "Médico no encontrado"}), 404

    return jsonify(medico), 200


@medicos_bp.route("", methods=["POST"])
def registrar_medico():
    datos = request.get_json(silent=True)

    if not isinstance(datos, dict):
        return jsonify({"error": "Debes enviar un JSON válido"}), 400

    campos = ["matricula", "nombre", "apellido", "id_especialidades"]

    for campo in campos:
        if campo not in datos or datos[campo] in (None, ""):
            return jsonify({"error": f"Falta el campo {campo}"}), 400

    if type(datos["id_especialidades"]) is not int or datos["id_especialidades"] < 1:
        return jsonify({"error": "El ID de especialidad debe ser un entero positivo"}), 400

    id_nuevo = crear_medico(
        datos["matricula"],
        datos["nombre"],
        datos["apellido"],
        datos["id_especialidades"]
    )

    return jsonify({
        "mensaje": "Médico registrado correctamente",
        "id": id_nuevo
    }), 201


@medicos_bp.route("/<int:id_medico>", methods=["PATCH"])
def actualizar_medico(id_medico):
    datos = request.get_json(silent=True)

    if not isinstance(datos, dict) or not datos:
        return jsonify({"error": "Debes enviar datos para modificar"}), 400

    campos = ["matricula", "nombre", "apellido", "id_especialidades"]

    for campo in datos:
        if campo not in campos:
            return jsonify({"error": "Campo no permitido"}), 400

    for campo in ["matricula", "nombre", "apellido"]:
        if campo in datos:
            if not isinstance(datos[campo], str) or not datos[campo].strip():
                return jsonify({"error": f"Valor inválido para {campo}"}), 400

    if "id_especialidades" in datos:
        id_esp = datos["id_especialidades"]
        if type(id_esp) is not int or id_esp < 1:
            return jsonify({"error": "Especialidad inválida"}), 400

    if obtener_medico_por_id(id_medico) is None:
        return jsonify({"error": "Médico no encontrado"}), 404

    modificar_medico(id_medico, datos)

    return jsonify({"mensaje": "Médico actualizado correctamente"}), 200


@medicos_bp.route("/<int:id_medico>", methods=["DELETE"])
def borrar_medico(id_medico):
    if obtener_medico_por_id(id_medico) is None:
        return jsonify({"error": "Médico no encontrado"}), 404

    eliminar_medico(id_medico)

    return jsonify({"mensaje": "Médico desactivado correctamente"}), 200


""" @medicos_bp.route("/especialidad/<int:id_especialidad>", methods=["GET"])
def obtener_medicos_por_especialidad(id_especialidad):
    medicos = listar_medicos_por_especialidad(id_especialidad)
    return jsonify(medicos), 200 """


@medicos_bp.route("/especialidad/<int:id_especialidad>", methods=["GET"])
def obtener_medicos_por_especialidad(id_especialidad):

    id_cobertura = request.args.get("id_cobertura")
    particular = request.args.get("particular")

    # Validamos el ID de cobertura si fue enviado.
    if id_cobertura is not None:
        try:
            id_cobertura = int(id_cobertura)

            if id_cobertura < 1:
                raise ValueError

        except ValueError:
            return jsonify({"error": "ID de cobertura inválido"}), 400

    # Validamos el parámetro particular.
    if particular is not None and particular not in ("true", "false"):
        return jsonify({"error": "El parámetro particular debe ser true o false"}), 400

    if id_cobertura is not None and particular == "true":
        return jsonify({
            "error": "No se puede enviar cobertura y particular al mismo tiempo"
        }), 400

    medicos = listar_medicos_por_especialidad(
        id_especialidad,
        id_cobertura=id_cobertura,
        particular=(particular == "true")
    )

    return jsonify(medicos), 200



@medicos_bp.route("/<int:id_medico>/agenda", methods=["GET"])
def consultar_agenda_medico(id_medico):

    if obtener_medico_por_id(id_medico) is None:
        return jsonify({"error": "Médico no encontrado"}), 404

    agenda = obtener_agenda_medico(id_medico)

    return jsonify(agenda), 200
