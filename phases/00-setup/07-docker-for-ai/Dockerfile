# Base: una imagen oficial con Linux + Python 3.12, versión liviana
FROM python:3.12-slim

# Instalar numpy dentro de la imagen
RUN pip install numpy==2.5.5
# Carpeta de trabajo dentro del contenedor (como hacer cd, y la crea si no existe)
WORKDIR /app

# Copiar tu script de la Mac a la imagen
COPY hola_docker.py .

# Qué se ejecuta cuando arranca el contenedor
CMD ["python", "hola_docker.py"]