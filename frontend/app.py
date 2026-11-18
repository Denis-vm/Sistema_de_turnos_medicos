import requests
import os
from flask import Flask, render_template, request


app = Flask(__name__)


# URL BASE DE LA API REST DEL BACKEND (PUERTO 5001)

API_URL = os.getenv("API_URL", 'http://localhost:5001/api/v1')


# pagina principal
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

# manejo de errores
@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_server_error(e):
    return render_template('500.html'), 500


if __name__ == '__main__':
    app.run(
        host='0.0.0.0', 
        port=5000, 
        debug=True)
