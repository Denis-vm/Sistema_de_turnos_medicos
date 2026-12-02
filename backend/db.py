import os
import mysql.connector
from pathlib import Path
from dotenv import load_dotenv

# Cargamos las variables de nuestro archivo .env
load_dotenv(Path(__file__).resolve().parent.parent / ".env")

# Función para conectarnos a MySQL
def get_connection():
    conexion = mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME"),
        charset="utf8mb4",
        use_unicode=True
    )

    return conexion

#Para que no se repita el código de conexión y ejecución de consultas, creamos una función que reciba la consulta SQL, 
# los parámetros y un flag para saber si es una consulta de modificación o no
# Esta función se encargará de abrir la conexión, ejecutar la consulta y cerrar la conexión
def ejecutar_consulta(sql, parametros=None, modificar=False, obtener_uno=False):
    conexion = get_connection()

    if conexion is None:
        return None

    try:
        with conexion.cursor(dictionary=True) as cursor:
            cursor.execute(sql, parametros or ())

            if modificar:
                conexion.commit()

                if cursor.lastrowid:
                    return cursor.lastrowid

                return cursor.rowcount

            if obtener_uno:
                return cursor.fetchone()

            return cursor.fetchall()

    except Exception as error:
        if modificar:
            conexion.rollback()

        print(f"Error al ejecutar consulta: {error}")
        return None

    finally:
        conexion.close()