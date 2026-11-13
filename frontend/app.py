import requests

from flask import Flask, render_template, request


app = Flask(__name__)

# URL BASE DE LA API REST DEL BACKEND
API_URL = 'http://localhost:5001'
    

# Especialidades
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


# Coberturas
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


# Médicos según especialidad y cobertura
def obtener_medicos(id_especialidad, id_cobertura=None, particular=False):

    try:

        parametros = {}

        if id_cobertura is not None:
            parametros['id_cobertura'] = id_cobertura

        elif particular:
            parametros['particular'] = 'true'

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


# Disponibilidad de un médico para una fecha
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
        return {
            'horarios_disponibles': []
        }


# Página principal
@app.route('/')
def index():

    especialidades_lista = obtener_especialidades()

    return render_template(
        'index.html',
        especialidades=especialidades_lista
    )

# Listado de especialidades
@app.route('/especialidades')
def especialidades():

    especialidades_lista = obtener_especialidades()

    return render_template(
        'especialidades.html',
        especialidades=especialidades_lista
    )


# Solicitud de turnos
@app.route('/reserva/turnos', methods=['GET', 'POST'])
def solicitar_turno():

    especialidades_lista = obtener_especialidades()
    coberturas_lista = obtener_coberturas()

    # GET: comenzar desde el primer paso.
    if request.method == 'GET':
        return render_template(
            'reserva/turnos.html',
            especialidades=especialidades_lista,
            coberturas=coberturas_lista,
            etapa=1,
            datos_paciente={}
        )

    datos_paciente = request.form.to_dict()
    accion = datos_paciente.pop('accion', None)

    # --------------------------------------------------
    # PASO 1: seleccionar especialidad.
    # --------------------------------------------------
    if accion == 'continuar_especialidad':

        id_especialidad = datos_paciente.get('id_especialidad')

        try:
            id_especialidad = int(id_especialidad)

            if id_especialidad < 1:
                raise ValueError

        except (ValueError, TypeError):
            return 'Especialidad inválida', 400

        datos_paciente = {
            'id_especialidad': str(id_especialidad)
        }

        return render_template(
            'reserva/turnos.html',
            especialidades=especialidades_lista,
            coberturas=coberturas_lista,
            etapa=2,
            datos_paciente=datos_paciente
        )

    # Volver desde el paso 2 al paso 1.
    if accion == 'volver_especialidad':

        datos_paciente.pop('accion', None)

        return render_template(
            'reserva/turnos.html',
            especialidades=especialidades_lista,
            coberturas=coberturas_lista,
            etapa=1,
            datos_paciente=datos_paciente
        )

    # --------------------------------------------------
    # PASO 2: recibir los datos del paciente y buscar médicos.
    # --------------------------------------------------
    if accion == 'buscar_medicos':

        id_especialidad = datos_paciente.get('id_especialidad')
        id_cobertura = datos_paciente.get('id_cobertura')
        tiene_cobertura = datos_paciente.get('tiene_cobertura')

        try:
            id_especialidad = int(id_especialidad)

            if id_especialidad < 1:
                raise ValueError

        except (ValueError, TypeError):
            return 'Especialidad inválida', 400

        if tiene_cobertura == 'si':

            if not id_cobertura:
                return 'Tenés que seleccionar una cobertura', 400

            medicos_lista = obtener_medicos(
                id_especialidad,
                id_cobertura=id_cobertura
            )

        elif tiene_cobertura == 'no':

            # Buscar médicos que atienden de manera particular.
            medicos_lista = obtener_medicos(
                id_especialidad,
                particular=True
            )

        else:
            return 'Tenés que indicar si tenés cobertura médica', 400

        return render_template(
            'reserva/turnos.html',
            especialidades=especialidades_lista,
            coberturas=coberturas_lista,
            etapa=3,
            medicos=medicos_lista,
            datos_paciente=datos_paciente
        )

    # Volver desde el paso 3 al paso 2.
    if accion == 'volver_datos':

        datos_paciente.pop('accion', None)

        return render_template(
            'reserva/turnos.html',
            especialidades=especialidades_lista,
            coberturas=coberturas_lista,
            etapa=2,
            datos_paciente=datos_paciente
        )

    # --------------------------------------------------
    # PASO 3: seleccionar médico.
    # --------------------------------------------------
    if accion == 'elegir_medico':

        id_medico = datos_paciente.get('id_medico')

        try:
            id_medico = int(id_medico)

            if id_medico < 1:
                raise ValueError

        except (ValueError, TypeError):
            return 'Médico inválido', 400

        return render_template(
            'reserva/turnos.html',
            especialidades=especialidades_lista,
            coberturas=coberturas_lista,
            etapa=4,
            id_medico=id_medico,
            fecha=None,
            horarios=[],
            datos_paciente=datos_paciente
        )

    # Volver desde el paso 4 al paso 3.
    if accion == 'volver_medicos':

        datos_paciente.pop('accion', None)
        datos_paciente.pop('id_medico', None)
        datos_paciente.pop('fecha', None)

        id_especialidad = datos_paciente.get('id_especialidad')
        id_cobertura = datos_paciente.get('id_cobertura')
        tiene_cobertura = datos_paciente.get('tiene_cobertura')

        if tiene_cobertura == 'si':
            medicos_lista = obtener_medicos(
                id_especialidad,
                id_cobertura=id_cobertura
            )
        else:
            medicos_lista = obtener_medicos(
                id_especialidad,
                particular=True
            )

        return render_template(
            'reserva/turnos.html',
            especialidades=especialidades_lista,
            coberturas=coberturas_lista,
            etapa=3,
            medicos=medicos_lista,
            datos_paciente=datos_paciente
        )

    # --------------------------------------------------
    # PASO 4: elegir fecha y consultar horarios.
    # --------------------------------------------------
    if accion == 'buscar_horarios':

        id_medico = datos_paciente.get('id_medico')
        fecha = datos_paciente.get('fecha')

        try:
            id_medico = int(id_medico)

            if id_medico < 1:
                raise ValueError

        except (ValueError, TypeError):
            return 'Médico inválido', 400

        # Validar el formato de la fecha.
        try:
            from datetime import datetime
            datetime.strptime(fecha, '%Y-%m-%d')

        except (ValueError, TypeError):
            return 'La fecha no tiene un formato válido', 400

        disponibilidad = obtener_disponibilidad(
            id_medico,
            fecha
        )

        # La API puede devolver directamente una lista
        # o un objeto que contiene la lista de horarios.
        if isinstance(disponibilidad, dict):
            horarios = disponibilidad.get('horarios_disponibles', [])
        else:
            horarios = disponibilidad

        return render_template(
            'reserva/turnos.html',
            especialidades=especialidades_lista,
            coberturas=coberturas_lista,
            etapa=4,
            id_medico=id_medico,
            fecha=fecha,
            horarios=horarios,
            datos_paciente=datos_paciente
        )

    return 'Acción no válida', 400



if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=True)

