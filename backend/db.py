
import os
from pathlib import Path
import mysql.connector
from dotenv import load_dotenv

# Cargamos las variables de nuestro archivo .env
load_dotenv(Path(__file__).resolve().parent.parent / ".env")

# Función para conectarnos a MySQL
def get_connection():
    conexion = mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )

    return conexion
