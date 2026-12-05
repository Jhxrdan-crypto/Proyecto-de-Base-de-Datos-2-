
import psycopg2


def obtener_conexion():
    conexion = psycopg2.connect(
        host="localhost",
        port="5432",
        database="tienda",
        user="admin",
        password="admin123"
    )

    return conexion
