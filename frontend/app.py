from datetime import datetime

import requests
from flask import Flask, render_template, request

from frontend.api import (
    obtener_especialidades,
    obtener_coberturas,
    obtener_medicos,
    obtener_disponibilidad,
    obtener_agenda_disponible,
    enviar_turno
)


app = Flask(__name__)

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

    especialidades_lista = obtener_especialidades()
    coberturas_lista = obtener_coberturas()

    # GET: iniciar la solicitud de turno.
    if request.method == 'GET':

        return render_template(
            'reserva/turnos.html',
            especialidades=especialidades_lista,
            coberturas=coberturas_lista,
            etapa=1,
            datos_paciente={}
        )

    # Obtener los datos enviados por el formulario.
    datos_paciente = request.form.to_dict()
    accion = datos_paciente.pop('accion', None)

    # --------------------------------------------------
    # PASO 1: SELECCIONAR ESPECIALIDAD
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

    # Volver al paso 1.
    if accion == 'volver_especialidad':

        return render_template(
            'reserva/turnos.html',
            especialidades=especialidades_lista,
            coberturas=coberturas_lista,
            etapa=1,
            datos_paciente=datos_paciente
        )

    # --------------------------------------------------
    # PASO 2: DATOS DEL PACIENTE Y BÚSQUEDA DE MÉDICOS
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

    # Volver al paso 2.
    if accion == 'volver_datos':

        return render_template(
            'reserva/turnos.html',
            especialidades=especialidades_lista,
            coberturas=coberturas_lista,
            etapa=2,
            datos_paciente=datos_paciente
        )

    # --------------------------------------------------
    # PASO 3: SELECCIONAR MÉDICO
    # --------------------------------------------------
    if accion == 'elegir_medico':

        id_medico = datos_paciente.get('id_medico')

        try:
            id_medico = int(id_medico)

            if id_medico < 1:
                raise ValueError

        except (ValueError, TypeError):
            return 'Médico inválido', 400

        agenda_disponible = obtener_agenda_disponible(id_medico)

        return render_template(
            'reserva/turnos.html',
            especialidades=especialidades_lista,
            coberturas=coberturas_lista,
            etapa=4,
            id_medico=id_medico,
            agenda_disponible=agenda_disponible,
            datos_paciente=datos_paciente
        )

    # Volver al paso 3.
    if accion == 'volver_medicos':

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
    # PASO 4: SELECCIONAR HORARIO Y CREAR TURNO
    # --------------------------------------------------
    if accion == 'seleccionar_horario':

        fecha_hora = datos_paciente.get('fecha_hora')
        id_medico = datos_paciente.get('id_medico')
        id_consultorio = datos_paciente.get('id_consultorio')

        # Validar los identificadores.
        try:
            id_medico = int(id_medico)
            id_consultorio = int(id_consultorio)

            if id_medico < 1 or id_consultorio < 1:
                raise ValueError

        except (ValueError, TypeError):
            return 'Médico o consultorio inválido', 400

        # Validar y normalizar la fecha y hora.
        try:
            fecha_hora = str(fecha_hora).replace('T', ' ')

            fecha_hora = datetime.strptime(
                fecha_hora,
                '%Y-%m-%d %H:%M:%S'
            ).strftime('%Y-%m-%d %H:%M:%S')

        except (ValueError, TypeError):
            return 'La fecha y hora seleccionadas no son válidas', 400

        fecha = fecha_hora[:10]

        # Verificar que el horario siga disponible.
        disponibilidad = obtener_disponibilidad(
            id_medico,
            fecha
        )

        if not isinstance(disponibilidad, dict):
            return 'No se pudo verificar la disponibilidad', 500

        horarios = disponibilidad.get('horarios_disponibles', [])

        horario_disponible = any(
            str(horario.get('fecha_hora', '')).replace('T', ' ') == fecha_hora
            and str(horario.get('id_consultorio')) == str(id_consultorio)
            for horario in horarios
        )

        if not horario_disponible:

            agenda_disponible = obtener_agenda_disponible(id_medico)

            return render_template(
                'reserva/turnos.html',
                especialidades=especialidades_lista,
                coberturas=coberturas_lista,
                etapa=4,
                id_medico=id_medico,
                agenda_disponible=agenda_disponible,
                datos_paciente=datos_paciente,
                error='El horario seleccionado ya no está disponible. Elegí otro.'
            )

        # Determinar la modalidad de pago.
        tiene_cobertura = datos_paciente.get('tiene_cobertura')

        if tiene_cobertura == 'si':

            id_cobertura = datos_paciente.get('id_cobertura')

            if not id_cobertura:
                return 'No se seleccionó una cobertura médica', 400

            try:
                id_cobertura = int(id_cobertura)
            except (ValueError, TypeError):
                return 'La cobertura seleccionada no es válida', 400

            modalidad_pago = 'cobertura'

        elif tiene_cobertura == 'no':

            id_cobertura = None
            modalidad_pago = 'particular'

        else:
            return 'No se indicó si el paciente tiene cobertura', 400

        # Preparar los datos para enviar al backend.
        datos_turno = {
            'fecha_hora': fecha_hora,
            'dni': datos_paciente.get('dni', '').strip(),
            'nombre': datos_paciente.get('nombre', '').strip(),
            'apellido': datos_paciente.get('apellido', '').strip(),
            'email': datos_paciente.get('email', '').strip(),
            'fecha_nacimiento': datos_paciente.get('fecha_nacimiento'),
            'telefono': datos_paciente.get('telefono'),
            'id_medico': id_medico,
            'id_consultorio': id_consultorio,
            'id_cobertura': id_cobertura
        }

        # Enviar la reserva al backend.
        try:

            respuesta_turno = enviar_turno(datos_turno)

            id_turno = respuesta_turno.get('id')

            if not id_turno:
                return 'No se pudo confirmar la creación del turno', 500

            # Mostrar la confirmación.
            return render_template(
                'reserva/turnos.html',
                especialidades=especialidades_lista,
                coberturas=coberturas_lista,
                etapa=5,
                id_turno=id_turno,
                fecha_hora=fecha_hora,
                id_medico=id_medico,
                modalidad_pago=modalidad_pago,
                datos_paciente=datos_paciente
            )

        except requests.RequestException as error:

            print(f'Error al procesar la reserva: {error}')

            mensaje_error = 'Ocurrió un problema al registrar la reserva.'

            if error.response is not None:
                try:
                    respuesta_error = error.response.json()
                    mensaje_error = respuesta_error.get('error', mensaje_error)
                except ValueError:
                    pass

            return render_template(
                'reserva/turnos.html',
                especialidades=especialidades_lista,
                coberturas=coberturas_lista,
                etapa=4,
                id_medico=id_medico,
                agenda_disponible=obtener_agenda_disponible(id_medico),
                datos_paciente=datos_paciente,
                error=mensaje_error
            )

    return 'Acción no válida', 400

# --------------------------------------------------
# INICIAR APLICACIÓN
# --------------------------------------------------
if __name__ == '__main__':
    app.run(
        host='127.0.0.1',
        port=5000,
        debug=True
    )
