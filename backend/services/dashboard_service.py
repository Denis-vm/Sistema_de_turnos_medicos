
from datetime import datetime, timedelta
import unicodedata

from backend.services import turnos_service
from backend.repositories import (
    agenda_repository,
    medicos_repository,
    consultorios_repository,
    especialidades_repository
)


ESTADOS = {
    "reservado": "Reservado",
    "confirmado": "Confirmado",
    "atendido": "Atendido",
    "cancelado": "Cancelado",
    "ausente": "Ausente",
    "disponible": "Disponible"
}

HORAS = list(range(8, 20))

ESTADOS_OCUPADOS = {
    "reservado",
    "confirmado",
    "atendido",
    "ausente"
}


def normalizar_texto(texto):
    texto = str(texto).lower().strip()
    texto = unicodedata.normalize("NFD", texto)
    return "".join(
        caracter for caracter in texto
        if unicodedata.category(caracter) != "Mn"
    )


def obtener_datos_dashboard(fecha_dt=None):

    hoy = fecha_dt if fecha_dt is not None else datetime.now()
    dias_semana = [
    "lunes",
    "martes",
    "miércoles",
    "jueves",
    "viernes",
    "sábado",
    "domingo"
]

    dia_hoy = normalizar_texto(
        dias_semana[hoy.weekday()]
    )   

    # Obtener datos desde los repositorios existentes.
    agendas = agenda_repository.listar_agendas()
    medicos = medicos_repository.listar_medicos()
    consultorios = consultorios_repository.obtener_todos()

    especialidades = especialidades_repository.obtener_todas()

    # Esta función también actualiza los estados automáticos.
    turnos = turnos_service.obtener_todos_los_turnos()

    medicos_por_id = {
        medico["id"]: medico
        for medico in medicos
    }

    especialidades_por_id = {
        especialidad["id"]: especialidad["nombre"]
        for especialidad in especialidades
    }

    consultorios_por_id = {
        consultorio["id"]: consultorio
        for consultorio in consultorios
    }

    # Filtrar las agendas correspondientes al día actual.
    agendas_hoy = [
        agenda for agenda in agendas
        if normalizar_texto(agenda["dia_semana"]) == dia_hoy
    ]

    turnos_hoy = [
        turno for turno in turnos
        if turno["fecha_hora"].date() == hoy.date()
    ]

    filas = []
    conteo = {estado: 0 for estado in ESTADOS}
    total_horarios = 0
    horarios_ocupados = 0

    # Una fila por médico y consultorio.
    grupos = {}

    for agenda in agendas_hoy:

        id_medico = agenda["id_medico"]
        id_consultorio = agenda["id_consultorio"]

        medico = medicos_por_id.get(id_medico)
        consultorio = consultorios_por_id.get(id_consultorio)

        if not medico or not consultorio:
            continue

        clave = (id_medico, id_consultorio)

        if clave not in grupos:
            grupos[clave] = {
                "medico": medico,
                "consultorio": consultorio,
                "agendas": []
            }

        grupos[clave]["agendas"].append(agenda)

    for grupo in grupos.values():

        medico = grupo["medico"]
        consultorio = grupo["consultorio"]

        id_medico = medico["id"]
        id_consultorio = consultorio["id"]

        especialidad = especialidades_por_id.get(
            medico["id_especialidades"],
            "Sin especialidad"
        )

        # Crear las 12 celdas correspondientes a las horas.
        celdas = [
            {"turnos": []}
            for _ in HORAS
        ]

        for agenda in grupo["agendas"]:

            inicio = datetime.strptime(
                str(agenda["hora_inicio"])[:8],
                "%H:%M:%S"
            )

            fin = datetime.strptime(
                str(agenda["hora_fin"])[:8],
                "%H:%M:%S"
            )

            duracion = agenda["duracion_turno"]

            hora_actual = inicio

            while hora_actual + timedelta(
                minutes=duracion
            ) <= fin:

                hora = hora_actual.hour

                if hora in HORAS:

                    indice = hora - HORAS[0]

                    fecha_hora_slot = datetime.combine(
                        hoy.date(),
                        hora_actual.time()
                    )

                    fecha_fin_slot = (
                        fecha_hora_slot
                        + timedelta(minutes=duracion)
                    )

                    turno_encontrado = None

                    for turno in turnos_hoy:
                        if turno["estado"] == "cancelado":
                            continue

                        if (
                            turno["id_medico"] != id_medico
                            or turno["id_consultorio"] != id_consultorio
                        ):
                            continue

                        inicio_turno = turno["fecha_hora"]
                        fin_turno = inicio_turno + timedelta(
                            minutes=duracion
                        )

                        if (
                            fecha_hora_slot < fin_turno
                            and fecha_fin_slot > inicio_turno
                        ):
                            turno_encontrado = turno
                            break

                    estado = (
                        turno_encontrado["estado"]
                        if turno_encontrado
                        else "disponible"
                    )

                    etiqueta = (
                        fecha_hora_slot.strftime("%H:%M")
                        + " - "
                        + ESTADOS[estado]
                    )

                    celdas[indice]["turnos"].append({
                        "hora": fecha_hora_slot.strftime("%H:%M"),
                        "estado": estado,
                        "label": etiqueta
                    })

                    conteo[estado] += 1
                    total_horarios += 1

                    if estado in ESTADOS_OCUPADOS:
                        horarios_ocupados += 1

                hora_actual += timedelta(minutes=duracion)

        # Ordenar los dos horarios de cada hora.
        for celda in celdas:
            celda["turnos"].sort(key=lambda turno: turno["hora"])

        horas_agenda = [
            agenda for agenda in grupo["agendas"]
        ]

        hora_inicio = min(
            str(a["hora_inicio"])[:5]
            for a in horas_agenda
        )

        hora_fin = max(
            str(a["hora_fin"])[:5]
            for a in horas_agenda
        )

        hora_inicio_numero = int(hora_inicio[:2])

        turno_dia = (
            "manana"
            if hora_inicio_numero < 13
            else "tarde"
        )

        filas.append({
            "nombre": f'{medico["nombre"]} {medico["apellido"]}',
            "especialidad": especialidad,
            "consultorio": consultorio["numero"],
            "turno": turno_dia,
            "celdas": celdas
        })

    ocupacion = (
        round(horarios_ocupados / total_horarios * 100)
        if total_horarios
        else 0
    )

    # Preparar las tarjetas de consultorios.
    consultorios_dashboard = []

    for consultorio in consultorios:

        medicos_asignados = []
        especialidades_consultorio = set()

        for agenda in agendas_hoy:

            if agenda["id_consultorio"] != consultorio["id"]:
                continue

            medico = medicos_por_id.get(agenda["id_medico"])

            if not medico:
                continue

            especialidad = especialidades_por_id.get(
                medico["id_especialidades"],
                "Sin especialidad"
            )

            especialidades_consultorio.add(especialidad)

            medicos_asignados.append({
                "nombre": f'{medico["nombre"]} {medico["apellido"]}',
                "rango": (
                    f'{str(agenda["hora_inicio"])[:5]} - '
                    f'{str(agenda["hora_fin"])[:5]}'
                )
            })

        consultorios_dashboard.append({
            "numero": consultorio["numero"],
            "especialidad": ", ".join(
                sorted(especialidades_consultorio)
            ) or "Sin especialidad asignada",
            "medicos": medicos_asignados
        })

    return {
        "horas": HORAS,
        "estados": ESTADOS,
        "agenda": {
            "filas": filas,
            "conteo": conteo,
            "ocupacion": ocupacion,
            "ahora": datetime.now().hour if hoy.date() == datetime.now().date() else None
        },
        "consultorios": consultorios_dashboard
    }
