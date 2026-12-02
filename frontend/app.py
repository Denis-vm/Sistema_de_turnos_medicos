import os
from datetime import datetime
from pathlib import Path

import requests
from dotenv import load_dotenv
from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session
)

from frontend.api import (
    obtener_especialidades,
    obtener_coberturas,
    obtener_datos_iniciales,
    obtener_medicos,
    obtener_agenda_disponible,
    enviar_turno
)


# --------------------------------------------------
# CONFIGURACIÓN
# --------------------------------------------------

# Cargar el .env ubicado en la carpeta raíz del proyecto.
RUTA_ENV = Path(__file__).resolve().parent.parent / '.env'
load_dotenv(RUTA_ENV)

app = Flask(__name__)

app.secret_key = os.getenv('FRONTEND_SECRET_KEY')

if not app.secret_key:
    raise RuntimeError(
        'Falta configurar FRONTEND_SECRET_KEY en el archivo .env'
    )

API_URL = os.getenv(
    'API_URL',
    'http://localhost:5001'
)


# --------------------------------------------------
# PÁGINA PRINCIPAL
# --------------------------------------------------

@app.route('/')
def index():

    especialidades_lista = obtener_especialidades()

    return render_template(
        'index.html',
        especialidades=especialidades_lista
    )


# --------------------------------------------------
# LISTADO DE ESPECIALIDADES
# --------------------------------------------------

@app.route('/especialidades')
def especialidades():

    especialidades_lista = obtener_especialidades()

    return render_template(
        'especialidades.html',
        especialidades=especialidades_lista
    )


# --------------------------------------------------
# SOLICITUD DE TURNOS
# --------------------------------------------------

@app.route('/reserva/turnos', methods=['GET', 'POST'])
def solicitar_turno():

    if request.method == 'GET':

        especialidades_lista, coberturas_lista = obtener_datos_iniciales()

        return render_template(
            'reserva/turnos.html',
            especialidades=especialidades_lista,
            coberturas=coberturas_lista,
            etapa=1,
            datos_paciente={}
        )

    datos_paciente = request.form.to_dict()
    accion = datos_paciente.pop('accion', None)

    # PASO 1: SELECCIONAR ESPECIALIDAD

    if accion == 'continuar_especialidad':

        try:
            id_especialidad = int(
                datos_paciente.get('id_especialidad')
            )

            if id_especialidad < 1:
                raise ValueError

        except (ValueError, TypeError):
            return 'Especialidad inválida', 400

        datos_paciente = {
            'id_especialidad': str(id_especialidad)
        }

        return render_template(
            'reserva/turnos.html',
            coberturas=obtener_coberturas(),
            etapa=2,
            datos_paciente=datos_paciente
        )

    if accion == 'volver_especialidad':

        especialidades_lista = obtener_especialidades()
        return render_template(
            'reserva/turnos.html',
            especialidades=especialidades_lista,
            etapa=1,
            datos_paciente=datos_paciente
        )

    # PASO 2: DATOS DEL PACIENTE Y BÚSQUEDA DE MÉDICOS
    if accion == 'buscar_medicos':

        id_especialidad = datos_paciente.get('id_especialidad')
        id_cobertura = datos_paciente.get('id_cobertura')
        tiene_cobertura = datos_paciente.get('tiene_cobertura')

        if tiene_cobertura == 'si' and id_cobertura:
            medicos_lista = obtener_medicos(
                id_especialidad,
                id_cobertura=id_cobertura
            )

        elif tiene_cobertura == 'no':
            medicos_lista = obtener_medicos(
                id_especialidad,
                particular=True
            )

        else:
            return 'Tenés que indicar una cobertura médica válida.', 400

        if medicos_lista is None:
            return render_template(
                'reserva/turnos.html',
                etapa=2,
                datos_paciente=datos_paciente,
                error='No se pudo consultar la lista de médicos. Intentá nuevamente.'
            ), 503

        return render_template(
            'reserva/turnos.html',
            etapa=3,
            medicos=medicos_lista,
            datos_paciente=datos_paciente
        )

    if accion == 'volver_datos':

        coberturas_lista = obtener_coberturas()
        return render_template(
            'reserva/turnos.html',
            coberturas=coberturas_lista,
            etapa=2,
            datos_paciente=datos_paciente
        )


    # PASO 3: SELECCIONAR MÉDICO

    if accion == 'elegir_medico':

        id_medico = datos_paciente.get('id_medico')

        agenda_disponible = obtener_agenda_disponible(id_medico)

        if agenda_disponible is None:
            return render_template(
                'reserva/turnos.html',
                etapa=3,
                datos_paciente=datos_paciente,
                error='No se pudo consultar la agenda del médico. Intentá nuevamente.'
            ), 503

        return render_template(
            'reserva/turnos.html',
            etapa=4,
            id_medico=id_medico,
            agenda_disponible=agenda_disponible,
            datos_paciente=datos_paciente
        )

    if accion == 'volver_medicos':

        datos_paciente.pop('id_medico', None)
        datos_paciente.pop('fecha', None)

        id_especialidad = datos_paciente.get('id_especialidad')
        id_cobertura = datos_paciente.get('id_cobertura')

        if datos_paciente.get('tiene_cobertura') == 'si':
            medicos_lista = obtener_medicos(
                id_especialidad,
                id_cobertura=id_cobertura
            )
        else:
            medicos_lista = obtener_medicos(
                id_especialidad,
                particular=True
            )
            
        if medicos_lista is None:
            return render_template(
                'reserva/turnos.html',
                etapa=3,
                datos_paciente=datos_paciente,
                error='No se pudo consultar la lista de médicos. Intentá nuevamente.'
            ), 503

        return render_template(
            'reserva/turnos.html',
            etapa=3,
            medicos=medicos_lista,
            datos_paciente=datos_paciente
        )

    # PASO 4: SELECCIONAR HORARIO Y CREAR TURNO
    if accion == 'seleccionar_horario':

        id_medico = datos_paciente.get('id_medico')
        id_cobertura = datos_paciente.get('id_cobertura')

        datos_turno = {
            'fecha_hora': datos_paciente.get('fecha_hora'),
            'dni': datos_paciente.get('dni', '').strip(),
            'nombre': datos_paciente.get('nombre', '').strip(),
            'apellido': datos_paciente.get('apellido', '').strip(),
            'email': datos_paciente.get('email', '').strip(),
            'fecha_nacimiento': datos_paciente.get('fecha_nacimiento'),
            'telefono': datos_paciente.get('telefono'),
            'id_medico': id_medico,
            'id_consultorio': datos_paciente.get('id_consultorio'),
            'id_cobertura': id_cobertura
        }

        try:
            respuesta_turno = enviar_turno(datos_turno)

            id_turno = respuesta_turno.get('id')
            datos_turno_confirmado = respuesta_turno.get('turno')

            if not id_turno or not datos_turno_confirmado:
                return (
                    'El turno fue reservado, pero no se pudieron obtener sus datos.',
                    500
                )

            modalidad_pago = datos_turno_confirmado.get('modalidad_pago')

            return render_template(
                'reserva/turnos.html',
                etapa=5,
                id_turno=id_turno,
                datos_turno=datos_turno_confirmado,
                datos_paciente=datos_paciente,
                modalidad_pago=modalidad_pago
            )

        except requests.RequestException as error:

            print(f'Error al procesar la reserva: {error}')

            mensaje_error = 'Ocurrió un problema al registrar la reserva.'

            if error.response is not None:
                try:
                    respuesta_error = error.response.json()
                    mensaje_error = respuesta_error.get(
                        'error',
                        mensaje_error
                    )
                except ValueError:
                    pass

            return render_template(
                'reserva/turnos.html',
                etapa=4,
                id_medico=id_medico,
                agenda_disponible=obtener_agenda_disponible(id_medico),
                datos_paciente=datos_paciente,
                error=mensaje_error
            )

    return 'Acción no válida', 400



# --------------------------------------------------
# GESTIONAR TURNO DESDE EL CORREO
# --------------------------------------------------

@app.route('/turno/gestionar', methods=['GET', 'POST'])
def gestionar_turno_frontend():

    if request.method == 'GET':

        token = request.args.get('token', '').strip()
        accion = request.args.get('accion', '').strip()

        if not token or accion != 'cancelar':
            return render_template(
                'turno_gestion.html',
                procesando=False,
                exito=False,
                mensaje='El enlace no es válido o está incompleto.'
            ), 400

        return render_template(
            'turno_gestion.html',
            procesando=True,
            token=token,
            accion=accion
        )

    token = request.form.get('token', '').strip()
    accion = request.form.get('accion', '').strip()

    if not token or accion != 'cancelar':
        return render_template(
            'turno_gestion.html',
            procesando=False,
            exito=False,
            mensaje='La solicitud no es válida.'
        ), 400

    try:
        respuesta = requests.post(
            f'{API_URL}/turnos/gestionar',
            json={
                'token': token,
                'accion': accion
            },
            timeout=10
        )

        try:
            resultado = respuesta.json()
        except ValueError:
            resultado = {}

        if respuesta.status_code == 200:
            return render_template(
                'turno_gestion.html',
                procesando=False,
                exito=True,
                mensaje=resultado.get(
                    'mensaje',
                    'La operación se realizó correctamente.'
                )
            )

        return render_template(
            'turno_gestion.html',
            procesando=False,
            exito=False,
            mensaje=resultado.get(
                'error',
                'No se pudo gestionar el turno.'
            )
        ), respuesta.status_code

    except requests.RequestException:
        return render_template(
            'turno_gestion.html',
            procesando=False,
            exito=False,
            mensaje='No se pudo conectar con el servidor. Intentá nuevamente.'
        ), 503


# --------------------------------------------------
# AUTENTICACIÓN ADMINISTRATIVA
# --------------------------------------------------

@app.route('/login', methods=['GET', 'POST'])
@app.route('/admin/acceso', methods=['GET', 'POST'])
def acceso_admin():

    error = None

    if request.method == 'POST':

        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')

        if not email or not password:
            return render_template(
                'acceso_admin.html',
                error='Completá todos los campos.'
            ), 400

        try:
            respuesta = requests.post(
                f'{API_URL}/auth/login',
                json={
                    'email': email,
                    'password': password
                },
                timeout=5
            )

            if respuesta.status_code == 200:

                datos = respuesta.json()
                access_token = datos.get('access_token')

                if not access_token:
                    error = 'El servidor no devolvió un token válido.'

                else:
                    session.clear()
                    session['access_token'] = access_token

                    return redirect(url_for('main_admin'))

            elif respuesta.status_code == 401:
                error = 'Correo o contraseña incorrectos.'

            else:
                error = respuesta.json().get(
                    'error',
                    'No se pudo iniciar sesión.'
                )

        except (requests.RequestException, ValueError):
            error = 'No se pudo conectar con el backend.'

    return render_template(
        'acceso_admin.html',
        error=error
    )


# --------------------------------------------------
# CERRAR SESIÓN
# --------------------------------------------------

@app.route('/admin/logout', methods=['POST'])
def logout():

    token = session.get('access_token')

    if token:
        try:
            requests.post(
                f'{API_URL}/auth/logout',
                headers={
                    'Authorization': f'Bearer {token}'
                },
                timeout=5
            )
        except requests.RequestException as error:
            print(f'Error al cerrar sesión en el backend: {error}')

    session.clear()

    return redirect(url_for('index'))


# --------------------------------------------------
# CHECK-IN DE RECEPCIÓN
# --------------------------------------------------
@app.route('/recepcion/check-in', methods=['GET', 'POST'])
def recepcion_checkin():

    acceso = verificar_acceso_admin()

    if acceso is not None:
        return acceso

    token = session.get('access_token')

    mensaje = None
    exito = False
    turno = None

    headers = {
        'Authorization': f'Bearer {token}'
    }

    if request.method == 'POST':

        id_turno = request.form.get('id_turno', '').strip()
        codigo = request.form.get('codigo', '').strip()

        if not codigo:
            mensaje = 'Ingresá o escaneá un código de confirmación.'

        elif id_turno and not id_turno.isdigit():
            mensaje = 'El número de turno debe ser válido.'

        else:
            try:

                if id_turno:
                    respuesta = requests.post(
                        f'{API_URL}/turnos/{id_turno}/check-in',
                        json={'codigo': codigo},
                        headers=headers,
                        timeout=10
                    )

                else:
                    respuesta = requests.post(
                        f'{API_URL}/turnos/check-in-qr',
                        json={'codigo': codigo},
                        headers=headers,
                        timeout=10
                    )

                if respuesta.status_code == 200:

                    datos = respuesta.json()

                    mensaje = datos.get(
                        'mensaje',
                        'Llegada registrada correctamente.'
                    )

                    turno = datos.get('turno')
                    exito = True

                elif respuesta.status_code in (401, 403):
                    session.clear()
                    return redirect(url_for('acceso_admin'))

                else:
                    mensaje = respuesta.json().get(
                        'error',
                        'No se pudo registrar la llegada.'
                    )

            except (requests.RequestException, ValueError):
                mensaje = 'No se pudo conectar con el backend.'

        if exito:
            session['checkin_turno'] = turno
            session['checkin_mensaje'] = mensaje
            return redirect(url_for('recepcion_checkin'))

    if request.method == 'GET':

        turno = session.pop('checkin_turno', None)
        mensaje = session.pop('checkin_mensaje', None)
        exito = mensaje is not None

    return render_template(
        'check_in.html',
        mensaje=mensaje,
        exito=exito,
        turno=turno
    )


# COMPROBAR ACCESO A PANTALLAS ADMINISTRATIVAS
def verificar_acceso_admin():

    token = session.get('access_token')

    if not token:
        return redirect(url_for('acceso_admin'))

    try:
        respuesta = requests.get(
            f'{API_URL}/usuarios',
            headers={
                'Authorization': f'Bearer {token}'
            },
            timeout=5
        )

    except requests.RequestException:
        return 'No se pudo verificar el acceso.', 503

    if respuesta.status_code in (401, 403):
        session.clear()
        return redirect(url_for('acceso_admin'))

    if respuesta.status_code != 200:
        return 'No se pudo verificar el acceso.', 503

    return None



# --------------------------------------------------
# LISTADO DE MÉDICOS
# --------------------------------------------------

@app.route('/admin/medicos')
def listar_medicos_frontend():

    acceso = verificar_acceso_admin()

    if acceso is not None:
        return acceso

    medicos = []
    error = None

    try:
        respuesta = requests.get(
            f'{API_URL}/medicos',
            timeout=5
        )

        respuesta.raise_for_status()
        medicos = respuesta.json()

    except (requests.RequestException, ValueError):
        error = 'No se pudieron cargar los médicos.'

    aviso = session.pop('aviso_medicos', None)

    return render_template(
        'lista_medicos.html',
        medicos=medicos,
        error=error,
        aviso=aviso
    )


# --------------------------------------------------
# VER TURNOS DE UN MÉDICO
# --------------------------------------------------

@app.route('/admin/medicos/<int:id_medico>/turnos')
def ver_turnos_medico(id_medico):

    acceso = verificar_acceso_admin()

    if acceso is not None:
        return acceso

    token = session.get('access_token')

    turnos_medico = []
    error = None

    try:
        respuesta = requests.get(
            f'{API_URL}/turnos/medico/{id_medico}',
            headers={
                'Authorization': f'Bearer {token}'
            },
            timeout=10
        )

        if respuesta.status_code == 200:

            turnos_medico = respuesta.json()

        elif respuesta.status_code in (401, 403):
            session.clear()
            return redirect(url_for('acceso_admin'))

        else:
            error = 'No se pudieron consultar los turnos.'

    except (requests.RequestException, ValueError):
        error = 'No se pudo conectar con el backend.'

    return render_template(
        'turnos_medico.html',
        turnos=turnos_medico,
        id_medico=id_medico,
        error=error
    )


# --------------------------------------------------
# DAR DE BAJA A UN MÉDICO
# --------------------------------------------------

@app.route('/admin/medicos/<int:id_medico>/baja', methods=['POST'])
def dar_de_baja_medico(id_medico):

    acceso = verificar_acceso_admin()

    if acceso is not None:
        return acceso

    token = session.get('access_token')

    try:
        respuesta = requests.delete(
            f'{API_URL}/medicos/{id_medico}',
            headers={
                'Authorization': f'Bearer {token}'
            },
            timeout=10
        )

        if respuesta.status_code == 200:
            session['aviso_medicos'] = 'Médico dado de baja correctamente.'

        elif respuesta.status_code in (401, 403):
            session.clear()
            return redirect(url_for('acceso_admin'))

        else:
            datos = respuesta.json()
            session['aviso_medicos'] = datos.get(
                'error',
                'No se pudo dar de baja al médico.'
            )

    except (requests.RequestException, ValueError):
        session['aviso_medicos'] = 'No se pudo completar la baja.'

    return redirect(url_for('listar_medicos_frontend'))


# --------------------------------------------------
# ALTA DE MÉDICOS
# --------------------------------------------------

@app.route('/admin/medicos/nuevo', methods=['GET', 'POST'])
def alta_medico():

    acceso = verificar_acceso_admin()

    if acceso is not None:
        return acceso

    token = session.get('access_token')

    error = None
    especialidades = []

    headers = {
        'Authorization': f'Bearer {token}'
    }

    try:
        respuesta = requests.get(
            f'{API_URL}/especialidades/',
            timeout=5
        )

        respuesta.raise_for_status()
        especialidades = respuesta.json()

    except (requests.RequestException, ValueError):
        error = 'No se pudieron cargar las especialidades.'


    if request.method == 'POST' and error is None:

        try:
            id_especialidad = int(
                request.form.get('id_especialidades', '')
            )
        except (ValueError, TypeError):
            id_especialidad = 0

        datos = {
            'nombre': request.form.get('nombre', '').strip(),
            'apellido': request.form.get('apellido', '').strip(),
            'dni': request.form.get('dni', '').strip(),
            'fecha_nacimiento': request.form.get(
                'fecha_nacimiento', ''
            ),
            'matricula': request.form.get('matricula', '').strip(),
            'id_especialidades': id_especialidad,
            'email': request.form.get('email', '').strip(),
            'telefono': request.form.get('telefono', '').strip()
        }

        try:
            respuesta = requests.post(
                f'{API_URL}/medicos',
                json=datos,
                headers=headers,
                timeout=10
            )

            resultado = respuesta.json()

            if respuesta.status_code == 201:

                id_nuevo = resultado.get('id')

                if id_nuevo:
                    return redirect(
                        url_for(
                            'configurar_agenda_medico',
                            id_medico=id_nuevo
                        )
                    )

                error = 'El médico se creó, pero no se recibió su identificador.'

            elif respuesta.status_code in (401, 403):
                session.clear()
                return redirect(url_for('acceso_admin'))

            else:
                error = resultado.get(
                    'error',
                    'No se pudo registrar el médico.'
                )

        except (requests.RequestException, ValueError):
            error = 'No se pudo conectar con el backend.'


    return render_template(
        'alta_medico.html',
        especialidades=especialidades,
        error=error
    )


# --------------------------------------------------
# CONFIGURAR AGENDA DEL MÉDICO
# --------------------------------------------------

@app.route(
    '/admin/medicos/<int:id_medico>/agenda',
    methods=['GET', 'POST']
)
def configurar_agenda_medico(id_medico):

    acceso = verificar_acceso_admin()

    if acceso is not None:
        return acceso

    token = session.get('access_token')

    error = None
    mensaje = None
    consultorios = []

    headers = {
        'Authorization': f'Bearer {token}'
    }

    dias_opciones = [
        ('lunes', 'Lunes'),
        ('martes', 'Martes'),
        ('miércoles', 'Miércoles'),
        ('jueves', 'Jueves'),
        ('viernes', 'Viernes'),
        ('sábado', 'Sábado'),
        ('domingo', 'Domingo')
    ]

    seleccionados = request.form.getlist('dias')

    try:
        respuesta = requests.get(
            f'{API_URL}/consultorios',
            timeout=5
        )

        respuesta.raise_for_status()
        consultorios = respuesta.json()

    except (requests.RequestException, ValueError):
        error = 'No se pudieron cargar los consultorios.'

    if request.method == 'POST' and error is None:

        try:
            id_consultorio = int(
                request.form.get('id_consultorio', '')
            )
        except (ValueError, TypeError):
            id_consultorio = 0

        inicio = request.form.get('hora_inicio', '')
        fin = request.form.get('hora_fin', '')

        try:
            duracion_turno = int(
                request.form.get('duracion_turno', 30)
            )
        except (ValueError, TypeError):
            duracion_turno = 0

        if not seleccionados:
            error = 'Seleccioná al menos un día de atención.'

        else:
            guardados = []
            fallidos = []

            for dia in seleccionados:

                datos = {
                    'dia_semana': dia,
                    'hora_inicio': inicio,
                    'hora_fin': fin,
                    'duracion_turno': duracion_turno,
                    'id_medico': id_medico,
                    'id_consultorio': id_consultorio
                }

                try:
                    respuesta = requests.post(
                        f'{API_URL}/agenda',
                        json=datos,
                        headers=headers,
                        timeout=10
                    )

                    if respuesta.status_code == 201:
                        guardados.append(dia)

                    elif respuesta.status_code in (401, 403):
                        session.clear()
                        return redirect(url_for('acceso_admin'))

                    else:
                        detalle = respuesta.json().get(
                            'error',
                            'No se pudo guardar.'
                        )
                        fallidos.append((dia, detalle))

                except (requests.RequestException, ValueError):
                    fallidos.append(
                        (dia, 'Error de conexión.')
                    )

            # El manejo de fallidos continúa debajo.

                if fallidos:

                    error = 'Algunos horarios no se guardaron: '
                    error += '; '.join(
                        f'{dia}: {detalle}'
                        for dia, detalle in fallidos
                    )

                    if guardados:
                        error += '. Días guardados: '
                        error += ', '.join(guardados)

                    seleccionados = [
                        dia for dia, detalle in fallidos
                    ]

                else:
                    return redirect(
                        url_for(
                            'configurar_agenda_medico',
                            id_medico=id_medico,
                            guardado=1
                        )
                    )

    if request.args.get('guardado') == '1':
        mensaje = '¡Agenda guardada correctamente!'

    return render_template(
        'agenda_medico.html',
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

    acceso = verificar_acceso_admin()

    if acceso is not None:
        return acceso

    token = session.get("access_token")
    headers = {
        "Authorization": f"Bearer {token}"
    }

    fecha = request.args.get("fecha")

    if not fecha:
        fecha = datetime.now().strftime("%Y-%m-%d")

    try:
        respuesta = requests.get(
            f"{API_URL}/admin/dashboard",
            headers=headers,
            params={"fecha": fecha},
            timeout=10
        )

        if respuesta.status_code in (401, 403):
            session.clear()
            return redirect(url_for("acceso_admin"))

        respuesta.raise_for_status()
        datos = respuesta.json()

    except requests.RequestException as error:
        print(f"Error al obtener el dashboard: {error}")
        return "No se pudieron cargar los datos del panel administrativo.", 503

    except ValueError as error:
        print(f"Respuesta inválida del dashboard: {error}")
        return "El servidor devolvió datos inválidos.", 500

    try:
        fecha_dt = datetime.strptime(fecha, "%Y-%m-%d")
    except ValueError:
        return "La fecha seleccionada no es válida.", 400

    dias = [
        "Lunes", "Martes", "Miércoles", "Jueves",
        "Viernes", "Sábado", "Domingo"
    ]

    meses = [
        "enero", "febrero", "marzo", "abril",
        "mayo", "junio", "julio", "agosto",
        "septiembre", "octubre", "noviembre", "diciembre"
    ]

    fecha_larga = (
        f"{dias[fecha_dt.weekday()]} {fecha_dt.day} de "
        f"{meses[fecha_dt.month - 1]} de {fecha_dt.year}"
    )

    return render_template(
        "admin_index.html",
        consultorios=datos["consultorios"],
        horas=datos["horas"],
        agenda=datos["agenda"],
        estados=datos["estados"],
        fecha_larga=fecha_larga,
        fecha_seleccionada=fecha
    )


# --------------------------------------------------
# MANEJO DE ERRORES
# --------------------------------------------------

@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404


@app.errorhandler(500)
def internal_server_error(e):
    return render_template('500.html'), 500


# --------------------------------------------------
# INICIAR APLICACIÓN
# --------------------------------------------------

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=os.getenv("FLASK_DEBUG", "false").lower() == "true"
    )