from flask import Flask, jsonify
from backend.routes.pacientes import pacientes_bp

app = Flask(__name__)
app.register_blueprint(pacientes_bp, url_prefix="/api/pacientes")

@app.route("/", methods=["GET"])
def inicio():
    return jsonify({
        "mensaje": "API del sistema de turnos médicos funcionando"
    })

if __name__ == "__main__":
    app.run(debug=True, port=5001)
