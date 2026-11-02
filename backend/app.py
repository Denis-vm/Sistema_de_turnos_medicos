from flask import Flask, jsonify
from backend.constants import BASE_URL
from backend.routes.especialidades import especialidades_bp
from backend.routes.turnos import turnos_bp

app = Flask(__name__)

app.register_blueprint(especialidades_bp, url_prefix=BASE_URL)
app.register_blueprint(turnos_bp, url_prefix=BASE_URL)

if __name__ == '__main__':
    app.run(
        host='127.0.0.1',
        port=5001,
        debug=True
    )
