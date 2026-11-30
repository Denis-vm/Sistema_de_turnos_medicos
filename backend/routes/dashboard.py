from flask import Blueprint, jsonify, request
from backend.validators.dashboard_validator import validar_parametros_dashboard
from backend.services.dashboard_service import obtener_datos_dashboard


dashboard_bp = Blueprint("dashboard", __name__)

@dashboard_bp.route("/admin/dashboard", methods=["GET"])
def get_dashboard_admin():
    fecha_param = request.args.get("fecha")
    fecha_dt, error = validar_parametros_dashboard(fecha_param)

    if error:
        return jsonify({"error": error}), 400

    try:
        datos = obtener_datos_dashboard(fecha_dt)
        return jsonify(datos), 200
    except Exception as e:
        return jsonify({
            "error": "Error al obtener los datos del dashboard",
            "detalle": str(e)
        }), 500
    