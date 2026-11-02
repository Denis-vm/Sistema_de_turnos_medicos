
from flask import Flask
from backend.routes.medicos import medicos_bp
from backend.routes.usuarios import usuarios_bp

app = Flask(__name__)

app.register_blueprint(medicos_bp, url_prefix="/medicos")
app.register_blueprint(usuarios_bp, url_prefix="/usuarios")

if __name__ == "__main__":
    app.run(debug=True)

