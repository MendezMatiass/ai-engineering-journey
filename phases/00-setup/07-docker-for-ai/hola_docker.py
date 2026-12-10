import platform            # info del sistema operativo donde corre el código
import sys                 # info del Python que está corriendo
from pathlib import Path   # para manejar rutas de archivos

import numpy as np         # la librería que vamos a meter en la imagen

print("Sistema:", platform.system(), platform.machine())  # ¿macOS o Linux? ¿qué chip?
print("Python:", sys.version.split()[0])                  # solo el número de versión
print("numpy:", np.__version__)                           # versión de numpy de ESTA caja

a = np.array([1, 2, 3])    # dos vectores, como en la 00.01
b = np.array([4, 5, 6])
producto = np.dot(a, b)    # 1*4 + 2*5 + 3*6
print("Producto punto:", producto)

salida = Path("/salida")   # la carpeta que va a ser la "puerta" (volumen)
if salida.exists():        # solo existe si conectamos un volumen ahí
    (salida / "resultados.txt").write_text(f"producto punto = {producto}\n")  # escribe el archivo
    print("Guardé /salida/resultados.txt")
else:
    print("No hay /salida: no guardo nada")