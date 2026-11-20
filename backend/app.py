
from flask import Flask, jsonify

from backend.constants import BASE_URL

from backend.routes.pacientes import pacientes_bp
from backend.routes.medicos import medicos_bp
from backend.routes.usuarios import usuarios_bp
from backend.routes.agenda import agenda_bp
from backend.routes.especialidades import especialidades_bp
from backend.routes.turnos import turnos_bp
from backend.routes.consultorios import consultorios_bp
from backend.routes.autenticacion import autenticacion_bp
from backend.routes.coberturas import coberturas_bp


app = Flask(__name__)

# Endpoints de médicos, usuarios y agendas
app.register_blueprint(medicos_bp, url_prefix="/medicos")
app.register_blueprint(usuarios_bp, url_prefix="/usuarios")
app.register_blueprint(agenda_bp, url_prefix="/agenda")

# Endpoints de pacientes
app.register_blueprint(pacientes_bp, url_prefix="/pacientes")

# Endpoints de especialidades y turnos
app.register_blueprint(especialidades_bp, url_prefix=BASE_URL)
app.register_blueprint(turnos_bp, url_prefix=BASE_URL)

# Endpoints de autenticación: login, renovación de token y logout
app.register_blueprint(autenticacion_bp, url_prefix="/auth")

# Endpoints de coberturas
app.register_blueprint(coberturas_bp, url_prefix="/coberturas")

# Endpoints de consultorios
app.register_blueprint(consultorios_bp, url_prefix=BASE_URL)

# Endpoints de autenticacion: login, refresh y logout
app.register_blueprint(autenticacion_bp, url_prefix="/auth")

@app.errorhandler(404)
def page_not_found(e):
    return jsonify({
        "error": "recurso no encontrado",
        "mensaje": "la ruta solicitada no existe en la api"
    }), 404


@app.errorhandler(500)
def internal_server_error(e):
    return jsonify({
        "error": "error interno del servidor",
        "mensaje": "ocurrio un problema inesperado en el servidor"
    }), 500

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5001,
        debug=True
    )