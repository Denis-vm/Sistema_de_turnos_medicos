
from flask import Flask
from backend.routes.medicos import medicos_bp

app = Flask(__name__)

app.register_blueprint(medicos_bp, url_prefix="/medicos")

if __name__ == "__main__":
    app.run(debug=True)

