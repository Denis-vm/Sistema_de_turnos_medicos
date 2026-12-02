import requests, os
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from dotenv import load_dotenv

# Cargar la configuración del proyecto.
RUTA_ENV = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(RUTA_ENV)

# URL BASE DE LA API REST DEL BACKEND
API_URL = os.getenv("API_URL", "http://localhost:5001")

# --------------------------------------------------
# ESPECIALIDADES
# --------------------------------------------------

def obtener_especialidades():

    try:
        response = requests.get(
            f'{API_URL}/especialidades/',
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
# OBTENER ESPECIALIDADES Y COBERTURAS EN PARALELO
# --------------------------------------------------

def obtener_datos_iniciales():
    with ThreadPoolExecutor(max_workers=2) as executor:

        tarea_especialidades = executor.submit(
            obtener_especialidades
        )

        tarea_coberturas = executor.submit(
            obtener_coberturas
        )

        especialidades = tarea_especialidades.result()
        coberturas = tarea_coberturas.result()

    return especialidades, coberturas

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
        return None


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

    try:
        response = requests.get(
            f'{API_URL}/agenda/medico/{id_medico}/disponibilidad/rango',
            timeout=10
        )

        response.raise_for_status()
        datos = response.json()
        return datos.get('dias_disponibles', [])

    except requests.RequestException as error:
        print(f'Error al consultar agenda disponible: {error}')
        return None


# --------------------------------------------------
# TURNOS
# --------------------------------------------------

def enviar_turno(datos_turno):

    response = requests.post(
        f'{API_URL}/turnos',
        json=datos_turno,
        timeout=30
    )
    response.raise_for_status()
    return response.json()


# --------------------------------------------------
# OBTENER UN TURNO POR ID
# --------------------------------------------------

def obtener_turno_por_id(id_turno):

    try:
        response = requests.get(
            f'{API_URL}/turnos/{id_turno}',
            timeout=5
        )
        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        print(f'Error al consultar el turno: {error}')
        return None