
from flask import Flask

from backend.routes.coberturas import coberturas_bp

app = Flask(__name__)

# Registrar endpoints de coberturas
app.register_blueprint(coberturas_bp, url_prefix="/coberturas")


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5001,
        debug=True
    )
