import requests
from datetime import date, timedelta

# URL BASE DE LA API REST DEL BACKEND
API_URL = 'http://localhost:5001'

# --------------------------------------------------
# ESPECIALIDADES
# --------------------------------------------------

def obtener_especialidades():

    try:
        response = requests.get(
            f'{API_URL}/especialidades',
            timeout=5
        )

        response.raise_for_status()

        return response.json()

    except requests.RequestException as error:
        print(f'Error al consultar especialidades: {error}')
        return []

# --------------------------------------------------
# COBERTURAS
# --------------------------------------------------

def obtener_coberturas():

    try:
        response = requests.get(
            f'{API_URL}/coberturas/',
            timeout=5
        )

        response.raise_for_status()

        return response.json()

    except requests.RequestException as error:
        print(f'Error al consultar coberturas: {error}')
        return []


# --------------------------------------------------
# MÉDICOS SEGÚN ESPECIALIDAD Y COBERTURA
# --------------------------------------------------

def obtener_medicos(id_especialidad, id_cobertura=None, particular=False):

    parametros = {}

    if id_cobertura is not None:
        parametros['id_cobertura'] = id_cobertura

    elif particular:
        parametros['particular'] = 'true'

    try:
        response = requests.get(
            f'{API_URL}/medicos/especialidad/{id_especialidad}',
            params=parametros,
            timeout=5
        )

        response.raise_for_status()

        return response.json()

    except requests.RequestException as error:
        print(f'Error al consultar médicos: {error}')
        return []


# --------------------------------------------------
# DISPONIBILIDAD DE UN MÉDICO
# --------------------------------------------------

def obtener_disponibilidad(id_medico, fecha):

    try:
        response = requests.get(
            f'{API_URL}/agenda/medico/{id_medico}/disponibilidad',
            params={'fecha': fecha},
            timeout=5
        )

        response.raise_for_status()

        return response.json()

    except requests.RequestException as error:
        print(f'Error al consultar disponibilidad: {error}')
        return {'horarios_disponibles': []}


# --------------------------------------------------
# AGENDA DE LOS PRÓXIMOS 14 DÍAS
# --------------------------------------------------

def obtener_agenda_disponible(id_medico):

    dias_disponibles = []
    hoy = date.today()

    for i in range(14):

        fecha = hoy + timedelta(days=i)
        fecha_texto = fecha.strftime('%Y-%m-%d')

        disponibilidad = obtener_disponibilidad(
            id_medico,
            fecha_texto
        )

        if isinstance(disponibilidad, dict):
            horarios = disponibilidad.get('horarios_disponibles', [])
        else:
            horarios = disponibilidad

        if horarios:
            dias_disponibles.append({
                'fecha': fecha_texto,
                'horarios': horarios
            })

    return dias_disponibles

# --------------------------------------------------
# TURNOS
# --------------------------------------------------

def enviar_turno(datos_turno):

    response = requests.post(
        f'{API_URL}/turnos/turnos',
        json=datos_turno,
        timeout=5
    )

    response.raise_for_status()

    return response.json()
