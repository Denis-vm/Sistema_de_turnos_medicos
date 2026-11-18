import requests
import os
from flask import Flask, render_template, request


app = Flask(__name__)


# URL BASE DE LA API REST DEL BACKEND (PUERTO 5001)

API_URL = os.getenv("API_URL", 'http://localhost:5001/api/v1')


# pagina principa
 
@app.route('/')
def index():

    especialidades_lista = []

    try:
        response = requests.get(
            f'{API_URL}/especialidades',
            timeout=5
        )

        response.raise_for_status()
        especialidades_lista = response.json()

    except requests.RequestException as error:
        print(f'Error al consultar especialidades: {error}')

    return render_template(
        'index.html',
        especialidades=especialidades_lista
    )


# listado especialidades
 
@app.route('/especialidades')
def especialidades():

    try:
        response = requests.get(
            f'{API_URL}/especialidades',
            timeout=5
        )

        if response.status_code == 200:
            especialidades_lista = response.json()
        else:
            especialidades_lista = []

    except requests.RequestException:
        especialidades_lista = []

    return render_template(
        'especialidades.html',
        especialidades=especialidades_lista
    )


if __name__ == '__main__':
    app.run(
        host='0.0.0.0', 
        port=5000, 
        debug=True)
