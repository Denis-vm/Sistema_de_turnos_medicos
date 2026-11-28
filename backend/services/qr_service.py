import qrcode
from io import BytesIO


def generar_qr(codigo):

    # Comprobar que exista un código.
    if not codigo or not str(codigo).strip():
        raise ValueError("El código de confirmación es obligatorio.")

    # Generar el código QR.
    imagen = qrcode.make(str(codigo))

    # Guardar la imagen en memoria como PNG.
    archivo = BytesIO()
    imagen.save(archivo, format="PNG")

    # Devolver la imagen como bytes.
    return archivo.getvalue()
