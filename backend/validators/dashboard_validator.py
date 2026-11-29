from datetime import datetime

def validar_parametros_dashboard(fecha_param: str | None) -> tuple[datetime | None, str | None]:
    """
    Valida el parámetro opcional ?fecha=YYYY-MM-DD.
    Si no se envía, devuelve la fecha actual.
    """

    if not fecha_param:
        return datetime.now(), None

    try:
        fecha_dt = datetime.strptime(fecha_param.strip(), "%Y-%m-%d")
        return fecha_dt, None
    except:
        return None, "Formato de fecha invalido. Debe ser YYYY-MM-DD."