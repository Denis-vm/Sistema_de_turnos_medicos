from datetime import datetime, timedelta
from collections import Counter
from zoneinfo import ZoneInfo

from backend.services.consultorios_service import obtener_todos_los_consultorios
from backend.services.medicos_service import listar_medicos
from backend.services.agenda_service import listar_agendas
from backend.services.turnos_service import obtener_todos_los_turnos
from backend.services.especialidades_service import obtener_todas_las_especialidades

ZONA_AR = ZoneInfo("America/Argentina/Buenos_Aires")

HORAS_AGENDA = list(range(8, 20))  # De 08:00 a 19:00 hs
HORARIOS_30_MIN = [
    f"{hora:02d}:{minuto:02d}"
    for hora in range(8, 20)
    for minuto in (0, 30)
]

DIAS_SEMANA = ["Lunes", "Martes", "Miercoles", "Jueves", "Viernes", "Sabado", "Domingo"]
DIAS_LARGOS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
MESES_LARGOS = [
    "enero", "febrero", "marzo", "abril", "mayo", "junio",
    "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"
]

ESTADOS = {
    "reservado": "Reservado",
    "confirmado": "Confirmado",
    "atendido": "Atendido",
    "cancelado": "Cancelado",
    "ausente": "Ausente",
    "disponible": "Disponible"
}


def _extraer_hora(valor) -> int:
    """Extrae la hora entera (0-23) sin importar si viene como timedelta, time, datetime o str."""
    if isinstance(valor, timedelta):
        return int(valor.total_seconds() // 3600)
    if isinstance(valor, str):
        # Soporta '08:00:00', '08:00' o '2026-11-28 08:00:00' / '2026-11-28T08:00:00'
        parte_hora = valor.replace("T", " ").split(" ")[-1]
        return int(parte_hora.split(":")[0])
    return valor.hour


def _extraer_fecha_str(valor) -> str:
    """Devuelve 'YYYY-MM-DD' sin importar si fecha_hora es datetime o string."""
    if isinstance(valor, str):
        return valor.replace("T", " ").split(" ")[0]
    return valor.strftime("%Y-%m-%d")

def _extraer_hora_minuto(valor) -> str:
    """Devuelve la hora en formato HH:MM."""

    if isinstance(valor, str):
        hora_texto = valor.replace("T", " ").split(" ")[-1]
        return ":".join(hora_texto.split(":")[:2])

    return valor.strftime("%H:%M")


def _formato_hhmm(valor) -> str:
    """Convierte hora_inicio / hora_fin a 'HH:MM'."""
    if isinstance(valor, timedelta):
        total_min = int(valor.total_seconds() // 60)
        return f"{total_min // 60:02d}:{total_min % 60:02d}"
    if isinstance(valor, str):
        partes = valor.split(":")
        return f"{int(partes[0]):02d}:{int(partes[1]):02d}"
    return valor.strftime("%H:%M")


def armar_consultorios_asignados(consultorios: list[dict], agendas: list[dict], mapa_medicos: dict) -> list[dict]:
    resultado = []
    consultorios_ord = sorted(
        consultorios,
        key=lambda c: (int(c["numero"]) if str(c["numero"]).isdigit() else 999, str(c["numero"]))
    )

    for c in consultorios_ord:
        agendas_cons = [a for a in agendas if a.get("id_consultorio") == c["id"]]
        medicos_vistos = {}
        especialidad_cons = "Sin asignar"

        for a in agendas_cons:
            id_med = a.get("id_medico")
            med = mapa_medicos.get(id_med)
            if not med:
                continue

            esp_nombre = med.get("especialidad") or med.get("nombre_especialidad") or "Sin especialidad"
            if especialidad_cons == "Sin asignar":
                especialidad_cons = esp_nombre

            if id_med not in medicos_vistos:
                medicos_vistos[id_med] = {
                    "nombre": f"Dr/a. {med['apellido']}",
                    "rango": f"{_formato_hhmm(a['hora_inicio'])} a {_formato_hhmm(a['hora_fin'])}",
                    "hora_inicio": _extraer_hora(a["hora_inicio"])
                }

        medicos_lista = sorted(medicos_vistos.values(), key=lambda m: m["hora_inicio"])
        for m in medicos_lista:
            m.pop("hora_inicio")

        resultado.append({
            "numero": c["numero"],
            "especialidad": especialidad_cons,
            "medicos": medicos_lista
        })

    return resultado


def armar_agenda_dia(
    fecha_dt: datetime,
    hora_actual: str,
    consultorios: list[dict],
    agendas: list[dict],
    turnos: list[dict],
    mapa_medicos: dict
) -> dict:
    dia_actual = DIAS_SEMANA[fecha_dt.weekday()]
    fecha_str = fecha_dt.strftime("%Y-%m-%d")

    mapa_num_cons = {c["id"]: c["numero"] for c in consultorios}

    agendas_hoy = [
        a for a in agendas
        if str(a.get("dia_semana", "")).lower() == dia_actual.lower()
        and a.get("id_medico") in mapa_medicos
    ]
    agendas_hoy.sort(
        key=lambda a: (str(mapa_num_cons.get(a.get("id_consultorio"), "")), _extraer_hora(a["hora_inicio"]))
    )

    # Indexamos los turnos de la fecha pedida por (id_medico, hora)
    mapa_turnos = {}
    for t in turnos:
        if _extraer_fecha_str(t["fecha_hora"]) == fecha_str:
            hora_t = _extraer_hora_minuto(t["fecha_hora"])
            mapa_turnos[(t["id_medico"], hora_t)] = t["estado"]

    filas = []
    conteo = Counter()

    for ag in agendas_hoy:
        id_med = ag["id_medico"]
        med = mapa_medicos[id_med]

        desde = _formato_hhmm(ag["hora_inicio"])
        hasta = _formato_hhmm(ag["hora_fin"])
        turno_franja = "manana" if desde < "13:00" else "tarde"

        celdas = []

        for horario in HORARIOS_30_MIN:
            if not (desde <= horario < hasta):
                celdas.append(None)
                continue

            estado = mapa_turnos.get((id_med, horario), "disponible")
            conteo[estado] += 1

            celdas.append({
                "hora": horario,
                "estado": estado,
                "label": ESTADOS.get(estado, estado.capitalize())
            })

        filas.append({
            "medico": {
                "id": id_med,
                "nombre": med["nombre"],
                "apellido": med["apellido"]
            },
            "nombre": f"Dr/a. {med['apellido']}",
            "especialidad": med.get("especialidad") or med.get("nombre_especialidad") or "",
            "consultorio": mapa_num_cons.get(ag.get("id_consultorio"), "-"),
            "turno": turno_franja,
            "celdas": celdas
        })

    total = sum(conteo.values()) or 1
    ocupados = conteo["reservado"] + conteo["confirmado"] + conteo["atendido"]

    return {
        "filas": filas,
        "conteo": {k: conteo.get(k, 0) for k in ESTADOS},
        "ocupacion": round(100 * ocupados / total),
        "ahora": hora_actual
    }


def obtener_datos_dashboard(fecha_dt: datetime) -> dict:
    ahora_dt = datetime.now(ZONA_AR)
    minuto_actual = 0 if ahora_dt.minute < 30 else 30
    hora_actual = f"{ahora_dt.hour:02d}:{minuto_actual:02d}"

    consultorios = obtener_todos_los_consultorios() or []
    medicos = listar_medicos() or []
    agendas = listar_agendas() or []
    turnos = obtener_todos_los_turnos() or []
    especialidades = obtener_todas_las_especialidades() or []

    mapa_esp = {e["id"]: e["nombre"] for e in especialidades}

    mapa_medicos = {}
    for m in medicos:
        if m.get("activo", 1) in (1, True):
            m_copia = dict(m)
            m_copia["especialidad"] = mapa_esp.get(m.get("id_especialidades"), "Sin especialidad")
            mapa_medicos[m["id"]] = m_copia

    fecha_larga = (
        f"{DIAS_LARGOS[fecha_dt.weekday()]} {fecha_dt.day} de "
        f"{MESES_LARGOS[fecha_dt.month - 1]} de {fecha_dt.year}"
    )

    return {
        "consultorios": armar_consultorios_asignados(consultorios, agendas, mapa_medicos),
        "horas": HORARIOS_30_MIN,
        "agenda": armar_agenda_dia(fecha_dt, hora_actual, consultorios, agendas, turnos, mapa_medicos),
        "estados": ESTADOS,
        "fecha_larga": fecha_larga
    }
