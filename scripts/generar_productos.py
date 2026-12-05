
import psycopg2
from psycopg2.extras import execute_values
import random

conexion = psycopg2.connect(
    host="localhost",
    port="5432",
    database="tienda",
    user="admin",
    password="admin123"
)

TOTAL_PRODUCTOS = 100000
TAMANO_LOTE = 5000

try:
    cursor = conexion.cursor()

    cursor.execute("SELECT id FROM categorias")
    categorias = [fila[0] for fila in cursor.fetchall()]

    if not categorias:
        raise Exception("No hay categorías registradas.")

    cursor.execute("SELECT COUNT(*) FROM productos")
    cantidad_actual = cursor.fetchone()[0]

    if cantidad_actual > 0:
        raise Exception(
            f"Ya existen {cantidad_actual} productos. "
            "No se generarán duplicados."
        )

    print("Iniciando la generación de productos...")

    random.seed(42)
    productos = []

    for numero in range(1, TOTAL_PRODUCTOS + 1):
        nombre = f"Producto {numero}"
        descripcion = f"Descripción del producto {numero}"
        precio = round(random.uniform(10, 2000), 2)
        categoria_id = random.choice(categorias)
        stock = random.randint(0, 100)

        productos.append((
            nombre,
            descripcion,
            precio,
            categoria_id,
            stock
        ))

    for inicio in range(0, TOTAL_PRODUCTOS, TAMANO_LOTE):
        lote = productos[inicio:inicio + TAMANO_LOTE]

        execute_values(
            cursor,
            """
            INSERT INTO productos
            (nombre, descripcion, precio, categoria_id, stock)
            VALUES %s
            """,
            lote
        )

        conexion.commit()

        insertados = min(inicio + TAMANO_LOTE, TOTAL_PRODUCTOS)
        print(f"Productos insertados: {insertados}/{TOTAL_PRODUCTOS}")

    print("¡Generación completada!")

except Exception as error:
    conexion.rollback()
    print("Ocurrió un error:", error)

finally:
    cursor.close()
    conexion.close()
