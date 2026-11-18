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


# LOGIN

AUTH_URL = 'http://127.0.0.1:5001/auth/login'


@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')

        if not email or not password:
            return render_template(
                'login.html',
                error='Complete todos los campos.'
            ), 400

        try:

            response = requests.post(
                AUTH_URL,
                json={
                    'email': email,
                    'password': password
                },
                timeout=5
            )

            if response.status_code == 200:

                datos = response.json()

                if not datos.get('access_token') or not datos.get('refresh_token'):
                    return render_template(
                        'login.html',
                        error='Respuesta de autenticacion invalida.'
                    ), 502

                return render_template(
                    'login.html',
                    mensaje='Credenciales correctas. Integracion del panel pendiente.'
                )

            elif response.status_code == 401:

                return render_template(
                    'login.html',
                    error='Correo o contraseña incorrectos.'
                ), 401

            elif response.status_code == 400:

                return render_template(
                    'login.html',
                    error='Los datos ingresados no son validos.'
                ), 400

            else:

                return render_template(
                    'login.html',
                    error='No se pudo iniciar sesion.'
                ), 502

        except (requests.RequestException, ValueError):

            return render_template(
                'login.html',
                error='Error de comunicacion con el servidor.'
            ), 502

    return render_template('login.html')
 

if __name__ == '__main__':
    app.run(
        host='0.0.0.0', 
        port=5000, 
        debug=True)

