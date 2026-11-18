from datetime import date
import re


def validar_datos_paciente(datos):
    # 1. Verificar campos obligatorios y que no estén vacíos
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

    # 2. Validar Formato del DNI
    dni_limpio = str(datos["dni"]).strip()
    if not re.fullmatch(r"[0-9]{7,8}", dni_limpio):
        return "El DNI debe contener 7 u 8 números"

    # 3. Validar Formato del Email
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", datos["email"].strip()):
        return "El email no tiene un formato válido"

    # 4. Validar Fecha de Nacimiento
    try:
        fecha_nac = date.fromisoformat(datos["fecha_nacimiento"])
        if fecha_nac > date.today():
            return "La fecha de nacimiento no puede ser futura"
    except (ValueError, TypeError):
        return "La fecha de nacimiento debe tener el formato YYYY-MM-DD"


    return None 
