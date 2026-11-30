from flask import Blueprint, jsonify

from backend.validators.permisos import requiere_personal_autorizado
from backend.services.dashboard_service import obtener_datos_dashboard


dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("", methods=["GET"])
@requiere_personal_autorizado
def obtener_dashboard():

    try:
        datos = obtener_datos_dashboard()
        return jsonify(datos), 200

    except Exception:
        return jsonify({
            "error": "No se pudieron obtener los datos del dashboard"
        }), 500
