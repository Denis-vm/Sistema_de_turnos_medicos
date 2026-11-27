import requests
import os
import secrets

from dotenv import load_dotenv
from flask import Flask, render_template, request, redirect, url_for, session

# Cargar las variables del archivo .env
load_dotenv()

app = Flask(__name__)

# Clave para proteger las sesiones del frontend
app.secret_key = os.environ["FRONTEND_SECRET_KEY"]

# Almacenar temporalmente los tokens de las sesiones
tokens_admin = {}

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
 

# ACCESO ADMINISTRATIVO
@app.route("/admin/acceso", methods=["GET", "POST"])
def acceso_admin():

    error = None

    if request.method == "POST":

        email = request.form.get("email", "")
        password = request.form.get("password", "")

        try:
            respuesta = requests.post(
                "http://127.0.0.1:5001/auth/login",
                json={
                    "email": email,
                    "password": password
                },
                timeout=5
            )

            if respuesta.status_code == 200:

                token = respuesta.json().get("access_token")

                if token:
                    session.clear()

                    identificador = secrets.token_urlsafe(32)
                    session["admin_id"] = identificador
                    tokens_admin[identificador] = token

                    return redirect(url_for("alta_medico"))

            error = "Email o contraseña incorrectos"

        except requests.RequestException:
            error = "No se pudo conectar con el backend"

    return render_template(
        "acceso_admin.html",
        error=error
    )


# ALTA DE MEDICOS
@app.route("/admin/medicos/nuevo", methods=["GET", "POST"])
def alta_medico():

    identificador = session.get("admin_id")
    token = tokens_admin.get(identificador)

    if not token:
        return redirect(url_for("acceso_admin"))

    mensaje = None
    error = None
    especialidades = []

    # Consultar especialidades existentes
    try:
        respuesta = requests.get(
            f"{API_URL}/especialidades",
            timeout=5
        )

        respuesta.raise_for_status()
        especialidades = respuesta.json()

    except requests.RequestException:
        error = "No se pudieron cargar las especialidades"

    # Procesar el formulario
    if request.method == "POST":

        try:
            id_especialidad = int(
                request.form.get("id_especialidades", "")
            )

        except (ValueError, TypeError):
            error = "Seleccioná una especialidad válida"

        else:
            datos = {
                "nombre": request.form.get("nombre", "").strip(),
                "apellido": request.form.get("apellido", "").strip(),
                "dni": request.form.get("dni", "").strip(),
                "fecha_nacimiento": request.form.get(
                    "fecha_nacimiento", ""
                ),
                "matricula": request.form.get("matricula", "").strip(),
                "id_especialidades": id_especialidad,
                "email": request.form.get("email", "").strip(),
                "telefono": request.form.get("telefono", "").strip()
            }


            try:
                respuesta = requests.post(
                    "http://127.0.0.1:5001/medicos",
                    json=datos,
                    headers={
                        "Authorization": "Bearer " + token
                    },
                    timeout=10
                )

                resultado = respuesta.json()

                if respuesta.status_code == 201:
                    id_nuevo = resultado.get("id")

                    return redirect(url_for(
                        "configurar_agenda_medico",
                        id_medico=id_nuevo
                    ))

                elif respuesta.status_code == 401:
                    error = "Sesión vencida. Volvé a iniciar sesión"

                else:
                    error = resultado.get(
                        "error",
                        "No se pudo registrar el médico"
                    )

            except requests.RequestException:
                error = "No se pudo conectar con el backend"


    return render_template(
        "alta_medico.html",
        especialidades=especialidades,
        mensaje=mensaje,
        error=error
    )


# CONFIGURAR AGENDA DEL MEDICO
@app.route("/admin/medicos/<int:id_medico>/agenda",
           methods=["GET", "POST"])
def configurar_agenda_medico(id_medico):

    token = tokens_admin.get(session.get("admin_id"))

    if not token:
        return redirect(url_for("acceso_admin"))

    error = None
    mensaje = None
    consultorios = []

    dias_opciones = [
        ("Lunes", "Lunes"),
        ("Martes", "Martes"),
        ("Miercoles", "Miércoles"),
        ("Jueves", "Jueves"),
        ("Viernes", "Viernes"),
        ("Sabado", "Sábado"),
        ("Domingo", "Domingo")
    ]

    seleccionados = request.form.getlist("dias")

    # Obtener los consultorios disponibles
    try:
        respuesta = requests.get(
            f"{API_URL}/consultorios",
            timeout=5
        )

        respuesta.raise_for_status()
        consultorios = respuesta.json()

    except (requests.RequestException, ValueError):
        error = "No se pudieron cargar los consultorios"

    # Procesar el formulario
    if request.method == "POST" and error is None:

        try:
            id_consultorio = int(
                request.form.get("id_consultorio", "")
            )
        except (ValueError, TypeError):
            id_consultorio = 0

        inicio = request.form.get("hora_inicio", "")
        fin = request.form.get("hora_fin", "")

        dias_validos = [
            valor for valor, nombre in dias_opciones
        ]

        if id_consultorio < 1:
            error = "Seleccioná un consultorio válido"

        elif not seleccionados or any(
            dia not in dias_validos for dia in seleccionados
        ):
            error = "Seleccioná días de atención válidos"

        elif not inicio or not fin or inicio >= fin:
            error = "Revisá los horarios de atención"

        else:
            guardados = []
            fallidos = []

            # Crear una agenda por cada día seleccionado
            for dia in seleccionados:

                datos = {
                    "dia_semana": dia,
                    "hora_inicio": inicio,
                    "hora_fin": fin,
                    "duracion_turno": 30,
                    "id_medico": id_medico,
                    "id_consultorio": id_consultorio
                }

                try:
                    respuesta = requests.post(
                        "http://127.0.0.1:5001/agenda",
                        json=datos,
                        headers={
                            "Authorization": "Bearer " + token
                        },
                        timeout=10
                    )

                    if respuesta.status_code == 201:
                        guardados.append(dia)

                    else:
                        detalle = respuesta.json().get(
                            "error", "No se pudo guardar"
                        )
                        fallidos.append((dia, detalle))

                except (requests.RequestException, ValueError):
                    fallidos.append(
                        (dia, "Error de conexión")
                    )

            # Mostrar si hubo errores
            if fallidos:
                error = "Algunos horarios no se guardaron: "
                error += "; ".join(
                    f"{dia}: {detalle}"
                    for dia, detalle in fallidos
                )

                if guardados:
                    error += ". Días guardados: "
                    error += ", ".join(guardados)

                seleccionados = [
                    dia for dia, detalle in fallidos
                ]

            else:
                return redirect(url_for(
                    "configurar_agenda_medico",
                    id_medico=id_medico,
                    guardado=1
                ))

    if request.args.get("guardado") == "1":
        mensaje = "¡Agenda guardada correctamente!"

    return render_template(
        "agenda_medico.html",
        id_medico=id_medico,
        consultorios=consultorios,
        dias_opciones=dias_opciones,
        seleccionados=seleccionados,
        mensaje=mensaje,
        error=error
    )

# Main Page - Admin
@app.route("/admin")
def main_admin():
    return render_template(
        "admin_index.html",
        consultorios = [
            {
                "numero": 1,
                "especialidad": "Cardiología",
                "medicos": [
                    {
                        "nombre": "Dr. Pérez",
                        "rango": "08:00 a 13:00"
                    },
                    {
                        "nombre": "Dra. Gómez",
                        "rango": "14:00 a 19:00"
                    }
                ]
            },
            {
                "numero": 2,
                "especialidad": "Pedriatría",
                "medicos": []
            }
        ],
        horas = [x for x in range(8, 20)],
        agenda = {
            "filas": [
                {
                    "medico": {"id":1, "nombre": "Juan", "apellido": "Peréz"},
                    "nombre": "Dr. Pérez",
                    "especialidad": "Cardiología",
                    "consultorio": 1,
                    "turno": "mañana",
                    "celdas": [
                        {"hora": "08:00", "estado": "atendido", "label": "Atendido"},
                        {"hora": "08:00", "estado": "reservado", "label": "Reservado"},
                        None
                    ]
                }
            ],
            "conteo": {
                "atendido": 12,
                "reservado": 8,
                "confirmado": 5,
                "disponible": 10,
                "ausente": 2,
                "cancelado": 1
            },
            "ocupacion": 66,
            "ahora": 11
        },
        estados = {
            "reservado": "Reservado",
            "confirmado": "Confirmado",
            "atendido": "Atendido",
            "cancelado": "Cancelado",
            "ausente": "Ausente",
            "disponible": "Disponible"
        }, 
        fecha_larga = "Miércoles 25 de noviembre de 2026"
    )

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

