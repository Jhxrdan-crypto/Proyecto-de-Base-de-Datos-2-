
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from app.database import obtener_conexion
import redis
import json
import time

app = FastAPI(title="API de Productos")

# Conexion con Redis
cache = redis.Redis(
    host="localhost",
    port=6379,
    decode_responses=True
)

TIEMPO_CACHE = 600


# Datos que recibiremos para actualizar el producto
class ProductoActualizar(BaseModel):
    precio: float


@app.get("/")
def inicio():
    return {
        "mensaje": "API de productos funcionando correctamente"
    }


@app.get("/productos/{producto_id}")
def obtener_producto(producto_id: int):

    inicio_tiempo = time.perf_counter()

    clave = f"producto:{producto_id}"

    # Buscar primero en Redis
    producto_cache = cache.get(clave)

    if producto_cache:
        tiempo_ms = (time.perf_counter() - inicio_tiempo) * 1000

        return {
            "fuente": "redis",
            "tiempo_ms": round(tiempo_ms, 3),
            "producto": json.loads(producto_cache)
        }

    # Consultar PostgreSQL si no existe en Redis
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    try:
        cursor.execute(
            """
            SELECT id, nombre, descripcion, precio, categoria_id, stock
            FROM productos
            WHERE id = %s
            """,
            (producto_id,)
        )

        producto = cursor.fetchone()

        if producto is None:
            raise HTTPException(
                status_code=404,
                detail="Producto no encontrado"
            )

        datos_producto = {
            "id": producto[0],
            "nombre": producto[1],
            "descripcion": producto[2],
            "precio": float(producto[3]),
            "categoria_id": producto[4],
            "stock": producto[5]
        }

        # Guardar en Redis durante 60 segundos
        cache.setex(
            clave,
            TIEMPO_CACHE,
            json.dumps(datos_producto)
        )

        tiempo_ms = (time.perf_counter() - inicio_tiempo) * 1000

        return {
            "fuente": "postgresql",
            "tiempo_ms": round(tiempo_ms, 3),
            "producto": datos_producto
        }

    finally:
        cursor.close()
        conexion.close()



@app.put("/productos/{producto_id}")
def actualizar_producto(
    producto_id: int,
    datos: ProductoActualizar
):

    conexion = obtener_conexion()
    cursor = conexion.cursor()

    try:
        cursor.execute(
            """
            UPDATE productos
            SET precio = %s
            WHERE id = %s
            RETURNING id, nombre, descripcion, precio, categoria_id, stock
            """,
            (datos.precio, producto_id)
        )

        producto = cursor.fetchone()

        if producto is None:
            raise HTTPException(
                status_code=404,
                detail="Producto no encontrado"
            )

        conexion.commit()

        # Invalidar la clave anterior de Redis
        clave = f"producto:{producto_id}"
        cache.delete(clave)

        return {
            "mensaje": "Producto actualizado correctamente",
            "producto": {
                "id": producto[0],
                "nombre": producto[1],
                "descripcion": producto[2],
                "precio": float(producto[3]),
                "categoria_id": producto[4],
                "stock": producto[5]
            }
        }

    except Exception:
        conexion.rollback()
        raise

    finally:
        cursor.close()
        conexion.close()


@app.get("/productos_postgres/{producto_id}")
def obtener_producto_postgres(producto_id: int):

    inicio_tiempo = time.perf_counter()

    conexion = obtener_conexion()
    cursor = conexion.cursor()

    try:
        cursor.execute(
            """
            SELECT id, nombre, descripcion, precio, categoria_id, stock
            FROM productos
            WHERE id = %s
            """,
            (producto_id,)
        )

        producto = cursor.fetchone()

        if producto is None:
            raise HTTPException(
                status_code=404,
                detail="Producto no encontrado"
            )

        tiempo_ms = (time.perf_counter() - inicio_tiempo) * 1000

        return {
            "fuente": "postgresql",
            "tiempo_ms": round(tiempo_ms, 3),
            "producto": {
                "id": producto[0],
                "nombre": producto[1],
                "descripcion": producto[2],
                "precio": float(producto[3]),
                "categoria_id": producto[4],
                "stock": producto[5]
            }
        }

    finally:
        cursor.close()
        conexion.close()

