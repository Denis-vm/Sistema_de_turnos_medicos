import requests

from flask import Flask, render_template, request


app = Flask(__name__)


# URL BASE DE LA API REST DEL BACKEND (PUERTO 5001)

API_URL = 'http://localhost:5001/api/v1'

#Especialidades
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
@app.route('/reserva/turnos')
def solicitar_turno():

    especialidades_lista = obtener_especialidades()

    return render_template(
        'reserva/turnos.html',
        especialidades=especialidades_lista
    )

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=True)
