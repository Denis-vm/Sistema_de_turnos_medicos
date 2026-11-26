from flask import Flask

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
app.register_blueprint(medicos_bp, url_prefix=f"{BASE_URL}/medicos")
app.register_blueprint(usuarios_bp, url_prefix=f"{BASE_URL}/usuarios")
app.register_blueprint(agenda_bp, url_prefix=f"{BASE_URL}/agenda")

# Endpoints de pacientes
app.register_blueprint(pacientes_bp, url_prefix=f"{BASE_URL}/pacientes")

# Endpoints de especialidades y turnos
app.register_blueprint(especialidades_bp, url_prefix=f"{BASE_URL}/especialidades")
app.register_blueprint(turnos_bp, url_prefix=f"{BASE_URL}/turnos")

# Endpoint de autenticación
app.register_blueprint(autenticacion_bp, url_prefix=f"{BASE_URL}/auth")

# Endpoints de coberturas y consultorios
app.register_blueprint(coberturas_bp, url_prefix=f"{BASE_URL}/coberturas")
app.register_blueprint(consultorios_bp, url_prefix=f"{BASE_URL}/consultorios")


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5001,
        debug=True
    )
