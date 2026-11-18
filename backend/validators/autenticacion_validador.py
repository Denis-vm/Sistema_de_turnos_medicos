
from backend.services.autenticacion_service import verificar_token


# Comprobar que una solicitud tenga un token de acceso válido
def validar_acceso(autorizacion):

    # Separar Bearer del token
    partes = autorizacion.split()

    # Comprobar que se haya enviado correctamente
    if len(partes) != 2 or partes[0].lower() != "bearer":
        return None, "Token de acceso no proporcionado", "token_invalido"

    # Verificar el JWT y la sesión en MySQL
    token = partes[1]

    return verificar_token(token)
