
from getpass import getpass

from backend.services.usuarios_service import (
    crear_usuario,
    listar_usuarios
)


def main():
    # Comprobar que podamos consultar la base de datos.
    usuarios = listar_usuarios()

    if not isinstance(usuarios, list):
        print("No se pudieron consultar los usuarios.")
        return

    # El administrador inicial se crea solo una vez.
    if any(
        usuario.get("rol") == "administrador"
        for usuario in usuarios
    ):
        print("Ya existe un administrador en esta base de datos.")
        return

    print("CREAR ADMINISTRADOR INICIAL")

    correo = input("Correo electrónico: ").strip()
    contrasena = getpass("Contraseña: ")
    confirmacion = getpass("Repetir contraseña: ")

    if contrasena != confirmacion:
        print("Las contraseñas no coinciden.")
        return

    datos = {
        "nombre": "Administrador",
        "apellido": "Inicial",
        "email": correo,
        "password": contrasena,
        "rol": "administrador"
    }

    id_nuevo, error, tipo_error = crear_usuario(datos)

    if error is not None:
        print(f"No se pudo crear el administrador: {error}")
        return

    print(f"Administrador creado correctamente. ID: {id_nuevo}")
    print("Ya podés iniciar sesión desde la página administrativa.")


if __name__ == "__main__":
    main()
