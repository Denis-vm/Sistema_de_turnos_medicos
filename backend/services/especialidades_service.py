
import backend.repositories.especialidades_repository as especialidades_repo


def obtener_todas_las_especialidades():
    return especialidades_repo.obtener_todas()


def obtener_especialidad_por_id(id_especialidad):
    return especialidades_repo.obtener_por_id(id_especialidad)


def crear_especialidad(nombre, descripcion=""):
    nombre_limpio = nombre.strip()
    descripcion_limpia = descripcion.strip() if descripcion else ""

    resultado = especialidades_repo.crear(nombre_limpio, descripcion_limpia)

    if resultado is None:
        raise RuntimeError("Error de base de datos")

    return resultado 


def modificar_especialidad(id_especialidad, nombre=None, descripcion=None):
    especialidad_actual = especialidades_repo.obtener_por_id(id_especialidad)

    if not especialidad_actual:
        raise ValueError("La especialidad especificada no existe.")

    # conserva los valores previos en una actualizacion parcial
    nuevo_nombre = (
        nombre.strip()
        if nombre is not None
        else especialidad_actual["nombre"]
    )

    nueva_descripcion = (
        descripcion.strip()
        if descripcion is not None
        else especialidad_actual["descripcion"]
    )

    resultado = especialidades_repo.modificar(id_especialidad, nuevo_nombre, nueva_descripcion)

    if resultado is None:
        raise RuntimeError("Error de base de datos")

    return resultado


def eliminar_especialidad(id_especialidad):
    especialidad = especialidades_repo.obtener_por_id(id_especialidad)

    if not especialidad:
        raise ValueError("La especialidad no existe.")

    # no eliminar si tiene medicos vinculados
    medicos_asociados = especialidades_repo.contar_medicos_asociados(
        id_especialidad
    )

    if medicos_asociados > 0:
        raise ValueError(
            "No se puede eliminar la especialidad porque tiene medicos asociados."
        )

    resultado = especialidades_repo.eliminar(id_especialidad)
    if resultado is None:
        raise RuntimeError("Error de base de datos")

    return resultado
