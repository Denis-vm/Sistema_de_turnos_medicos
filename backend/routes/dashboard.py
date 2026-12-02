from flask import Blueprint, jsonify, request, current_app

from backend.validators.permisos import requiere_personal_autorizado
from backend.validators.dashboard_validator import validar_parametros_dashboard
from backend.services.dashboard_service import obtener_datos_dashboard


dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/admin/dashboard", methods=["GET"])
@requiere_personal_autorizado
def obtener_dashboard():

    fecha_param = request.args.get("fecha")
    fecha_dt, error = validar_parametros_dashboard(fecha_param)

    if error:
        return jsonify({"error": error}), 400

    try:
        datos = obtener_datos_dashboard(fecha_dt)
        return jsonify(datos), 200

    except Exception:
        current_app.logger.exception("Error en el dashboard")
        return jsonify({
            "error": "No se pudieron obtener los datos del dashboard"
        }), 500