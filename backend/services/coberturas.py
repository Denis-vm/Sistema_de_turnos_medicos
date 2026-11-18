from backend.repositories.coberturas import (
    listar_coberturas,
    obtener_cobertura_por_id,
    crear_cobertura,
    actualizar_cobertura,
    eliminar_cobertura
)

from backend.validators.coberturas import validar_cobertura


def obtener_todas_las_coberturas():
    return listar_coberturas()


def obtener_cobertura(id):
    return obtener_cobertura_por_id(id)


def registrar_cobertura(datos):
    valido, mensaje = validar_cobertura(datos)

    if not valido:
        return {"error": mensaje}, 400

    resultado = crear_cobertura(datos)

    if resultado is None:
        return {"error": "No se pudo registrar la cobertura"}, 500

    return {"mensaje": "Cobertura registrada correctamente", "id": resultado}, 201


def modificar_cobertura(id, datos):
    cobertura = obtener_cobertura(id)

    if cobertura is None:
        return {"error": "La cobertura no existe"}, 404

    valido, mensaje = validar_cobertura(datos, es_actualizacion=True)

    if not valido:
        return {"error": mensaje}, 400

    resultado = actualizar_cobertura(id, datos)

    if resultado is None:
        return {"error": "No se pudo modificar la cobertura"}, 500

    return {"mensaje": "Cobertura modificada correctamente"}, 200


def dar_de_baja_cobertura(id):
    cobertura = obtener_cobertura(id)

    if cobertura is None:
        return {"error": "La cobertura no existe"}, 404

    if not cobertura["activa"]:
        return {"error": "La cobertura ya está dada de baja"}, 400

    resultado = eliminar_cobertura(id)

    if resultado is None:
        return {"error": "No se pudo eliminar la cobertura"}, 500

    return {"mensaje": "Cobertura dada de baja correctamente"}, 200
