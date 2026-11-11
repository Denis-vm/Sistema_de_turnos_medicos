

from werkzeug.security import generate_password_hash
from backend.repositories import usuarios_repository




def listar_usuarios():
    return usuarios_repository.listar_usuarios()


def obtener_usuario_por_id(id_usuario):
    return usuarios_repository.obtener_usuario_por_id(id_usuario)


# POST /usuarios
def crear_usuario(datos):

    campos = ["nombre", "apellido", "email", "password", "rol"]

    # Comprobar que estén todos los campos
    for campo in campos:
        if campo not in datos or not isinstance(datos[campo], str) or not datos[campo].strip():
            return None, f"Falta o es inválido el campo {campo}", "validacion"

    # Preparar los datos
    nombre = datos["nombre"].strip()
    apellido = datos["apellido"].strip()
    email = datos["email"].strip().lower()
    password = datos["password"]
    rol = datos["rol"]

    # Validar nombre y apellido
    if len(nombre) > 75 or len(apellido) > 75:
        return None, "Nombre o apellido demasiado largo", "validacion"

    # Validar el email
    if "@" not in email or len(email) > 150:
        return None, "Email no válido", "validacion"

    # Validar la contraseña
    if len(password) < 8:
        return None, "La contraseña debe tener al menos 8 caracteres", "validacion"

    # Validar el rol
    if rol not in ["administrador", "recepcionista"]:
        return None, "Rol no válido", "validacion"

    # Comprobar que el email no esté registrado
    if existe_email(email):
        return None, "El email ya está registrado", "conflicto"

    # Generar el hash de la contraseña
    password_hash = generate_password_hash(password)

    # Crear el usuario mediante el repository
    id_nuevo = usuarios_repository.crear_usuario(
        nombre,
        apellido,
        email,
        password_hash,
        rol
    )

    if id_nuevo is None:
        return None, "No se pudo registrar el usuario", "error_bd"

    return id_nuevo, None, None


# Comprobar si el email ya está registrado
def existe_email(email):
    usuario = usuarios_repository.buscar_usuario_por_email(email)

    return usuario is not None


# PATCH /usuarios/{id}
def modificar_usuario(id_usuario, datos):

    # Comprobar que el usuario exista
    usuario = obtener_usuario_por_id(id_usuario)

    if usuario is None:
        return None, "Usuario no encontrado", "no_encontrado"

    campos = ["nombre", "apellido", "email", "rol"]

    # Validar los campos recibidos
    for campo in datos:

        if campo not in campos:
            return None, "Campo no permitido", "validacion"

        if not isinstance(datos[campo], str) or not datos[campo].strip():
            return None, f"Valor inválido para {campo}", "validacion"

        datos[campo] = datos[campo].strip()

    # Validar el rol
    if "rol" in datos:
        if datos["rol"] not in ["administrador", "recepcionista"]:
            return None, "Rol no válido", "validacion"

    # Validar el email
    if "email" in datos:

        email = datos["email"].lower()
        datos["email"] = email

        if "@" not in email or len(email) > 150:
            return None, "Email no válido", "validacion"

        usuario_existente = usuarios_repository.buscar_usuario_por_email(email)

        if usuario_existente is not None:
            if usuario_existente["id"] != id_usuario:
                return None, "El email ya está registrado", "conflicto"

    # Validar la longitud del nombre y apellido
    for campo in ["nombre", "apellido"]:
        if campo in datos and len(datos[campo]) > 75:
            return None, f"El campo {campo} es demasiado largo", "validacion"

    # Modificar el usuario en MySQL
    resultado = usuarios_repository.modificar_usuario(id_usuario, datos)

    if resultado is None:
        return None, "No se pudo actualizar el usuario", "error_bd"

    return resultado, None, None


