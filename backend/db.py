import os
import mysql.connector
from dotenv import load_dotenv

load_dotenv()


def obtener_conexion():
    try:
        conexion = mysql.connector.connect(
            host=os.getenv("DB_HOST"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            database=os.getenv("DB_NAME"),
            port=int(os.getenv("DB_PORT", 3306))
        )

        return conexion

    except mysql.connector.Error as error:
        print(f"Error al conectar con MySQL: {error}")
        return None

    
def ejecutar_consulta(sql, parametros=None, modificar=False, obtener_uno=False):
    conexion = obtener_conexion()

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