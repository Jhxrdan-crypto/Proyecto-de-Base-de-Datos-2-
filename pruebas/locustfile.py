
from locust import HttpUser, task, between
import random

class UsuarioPrueba(HttpUser):
    wait_time = between(1, 2)

    @task
    def consultar_producto(self):

        # 80 % de consultas: productos frecuentes
        if random.random() < 0.8:
            producto_id = random.randint(1, 100)

        # 20 % de consultas: productos aleatorios
        else:
            producto_id = random.randint(101, 100000)

        self.client.get(
            f"/productos/{producto_id}",
            name="/productos/{producto_id}"
        )

