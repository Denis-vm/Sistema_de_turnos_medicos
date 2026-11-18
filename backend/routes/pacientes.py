from flask import Blueprint, jsonify, request
from backend.services.pacientes import (
    listar_pacientes,
    buscar_paciente_por_id,
    buscar_paciente_por_dni,
    crear_paciente,
    actualizar_paciente,
    eliminar_paciente
    )

from backend.validators.pacientes import validar_datos_paciente
from backend.validators.autenticacion_validador import validar_acceso

pacientes_bp = Blueprint("pacientes", __name__)

@pacientes_bp.route("/", methods=["GET"])
def obtener_pacientes():

    # Comprobar que el usuario esté autenticado
    contenido, error, tipo_error = validar_acceso(
        request.headers.get("Authorization", "")
    )

    if error is not None:

        if tipo_error == "configuracion":
            return jsonify({"error": "Error de autenticación"}), 500

        return jsonify({
            "error": "Token inválido o no proporcionado"
        }), 401


    pacientes = listar_pacientes()
    
    if pacientes is None:
        return jsonify({"mensaje": "Error al obtener la lista de pacientes"}), 500
    
    if not pacientes:
        return jsonify({"mensaje": "No se encontraron pacientes"}), 404
    
    return jsonify(pacientes), 200

@pacientes_bp.route("/<int:id>", methods=["GET"])
def obtener_paciente_por_id(id):

    # Comprobar que el usuario esté autenticado
    contenido, error, tipo_error = validar_acceso(
        request.headers.get("Authorization", "")
    )

    if error is not None:

        if tipo_error == "configuracion":
            return jsonify({"error": "Error de autenticación"}), 500

        return jsonify({
            "error": "Token inválido o no proporcionado"
        }), 401


    paciente = buscar_paciente_por_id(id)

    if paciente is None:
        return jsonify({"mensaje": "Paciente no encontrado"}), 404

    return jsonify(paciente), 200

@pacientes_bp.route("/dni/<string:dni>", methods=["GET"])
def obtener_paciente_por_dni(dni):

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


    paciente = buscar_paciente_por_dni(dni)

    if paciente is None:
        return jsonify({"mensaje": "Paciente no encontrado"}), 404

    return jsonify(paciente), 200

@pacientes_bp.route("/", methods=["POST"])
def agregar_paciente():

    datos = request.get_json(silent=True)

    if not isinstance(datos, dict):
        return jsonify({"mensaje": "Se debe enviar un objeto JSON"}), 400

    error_validacion = validar_datos_paciente(datos)

    if error_validacion:
        return jsonify({"mensaje": error_validacion}), 400

    dni = str(datos["dni"]).strip()

    paciente_existente = buscar_paciente_por_dni(dni)

    if paciente_existente is not None:
        return jsonify({"mensaje": "Ya existe un paciente con ese DNI"}), 409

    paciente_creado = crear_paciente(
        dni,
        datos["nombre"].strip(),
        datos["apellido"].strip(),
        datos["email"].strip(),
        datos["fecha_nacimiento"],
        datos.get("telefono")
    )

    if paciente_creado is None:
        return jsonify({"mensaje": "Error al crear el paciente"}), 500

    return jsonify({
        "mensaje": "Paciente creado correctamente",
        "id": paciente_creado
    }), 201

@pacientes_bp.route("/<int:id>", methods=["PUT"])
def modificar_paciente(id):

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
        return jsonify({"mensaje": "Se debe enviar un objeto JSON"}), 400

    error_validacion = validar_datos_paciente(datos)

    if error_validacion:
        return jsonify({"mensaje": error_validacion}), 400

    paciente_existente = buscar_paciente_por_id(id)

    if paciente_existente is None:
        return jsonify({"mensaje": "Paciente no encontrado"}), 404

    dni = str(datos["dni"]).strip()

    paciente_con_dni = buscar_paciente_por_dni(dni)

    if paciente_con_dni is not None and paciente_con_dni["id"] != id:
        return jsonify({"mensaje": "Ya existe otro paciente con ese DNI"}), 409

    actualizado = actualizar_paciente(
        id,
        dni,
        datos["nombre"].strip(),
        datos["apellido"].strip(),
        datos["email"].strip(),
        datos["fecha_nacimiento"],
        datos.get("telefono")
    )

    if actualizado is None:
        return jsonify({"mensaje": "Error al actualizar el paciente"}), 500

    return jsonify({"mensaje": "Paciente actualizado correctamente"}), 200


@pacientes_bp.route("/<int:id>", methods=["DELETE"])
def eliminar_paciente_por_id(id):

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
    paciente_existente = buscar_paciente_por_id(id)

    if paciente_existente is None:
        return jsonify({"mensaje": "Paciente no encontrado"}), 404

    eliminado = eliminar_paciente(id)

    if eliminado is None:
        return jsonify({"mensaje": "Error al eliminar el paciente"}), 500

    return jsonify({"mensaje": "Paciente eliminado correctamente"}), 200