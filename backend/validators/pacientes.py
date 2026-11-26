from datetime import date
import re

def validar_datos_paciente(datos):

    # Verificar que los datos tengan formato de diccionario.
    if not isinstance(datos, dict):
        return "Los datos del paciente deben enviarse en formato JSON"

    # 1. Verificar campos obligatorios.
    campos_obligatorios = [
        "dni",
        "nombre",
        "apellido",
        "email",
        "fecha_nacimiento",
    ]

    for campo in campos_obligatorios:
        if campo not in datos or not str(datos[campo]).strip():
            return f"El campo {campo} es obligatorio"

    # 2. Validar DNI: exactamente 8 números.
    dni = str(datos["dni"]).strip()

    if not re.fullmatch(r"[0-9]{8}", dni):
        return "El DNI debe contener exactamente 8 números"

    # 3. Validar nombre y apellido.
    patron_nombre = r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+(?:[ '-][A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+)*"

    for campo in ["nombre", "apellido"]:
        valor = str(datos[campo]).strip()

        if not re.fullmatch(patron_nombre, valor):
            return f"El campo {campo} solo puede contener letras, espacios, apóstrofes y guiones"

    # 4. Validar email.
    email = str(datos["email"]).strip()

    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        return "El email no tiene un formato válido"

    # 5. Validar fecha de nacimiento.
    try:
        fecha_nac = date.fromisoformat(str(datos["fecha_nacimiento"]))

        if fecha_nac > date.today():
            return "La fecha de nacimiento no puede ser futura"

    except (ValueError, TypeError):
        return "La fecha de nacimiento debe tener el formato YYYY-MM-DD"

    # 6. Validar teléfono si fue ingresado.
    telefono = str(datos.get("telefono") or "").strip()

    if telefono and not re.fullmatch(r"[0-9]{10}", telefono):
        return "El teléfono debe contener exactamente 10 números"

    return None