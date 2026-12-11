# Recorrido del trabajo real: Docker con GPU NVIDIA y Docker Compose

> Complemento de la lección 00.07 (Docker for AI). **Esto no lo corrí:** necesita un servidor Linux con GPU NVIDIA, y mi Mac (Apple Silicon) no tiene CUDA. Lo reconstruí leyendo, paso a paso, para entender cómo se usa Docker en un trabajo real.
> **Las salidas de este archivo son aproximadas:** muestran lo que se vería, no son salidas reales mías.

Los archivos originales están en el repo del curso: `phases/00-setup-and-tooling/07-docker-for-ai/code/Dockerfile` y `code/docker-compose.yml`.

---

## A · El Dockerfile de CUDA

**La escena:** entro a trabajar en una empresa y me dan acceso a un **servidor Linux en la nube con una GPU NVIDIA**. Tengo que dejar listo un entorno para entrenar modelos. Es el "momento 3" (entrenar en una GPU alquilada).

### A.1 · Darle la GPU a los contenedores: NVIDIA Container Toolkit

**El problema:** por defecto, un contenedor **no ve la GPU**.

**Quién hace qué:**

| Pieza | Dónde vive | Qué es |
|---|---|---|
| **Driver** de NVIDIA | En el **servidor** (no en la imagen) | El programa que maneja la placa física |
| **CUDA toolkit** | **Dentro de la imagen** | El software de NVIDIA que usa PyTorch (por eso CUDA 12.4 "viaja" con la imagen) |
| **NVIDIA Container Toolkit** | En el **servidor**, se instala una vez | El **puente**: le presta la GPU y el driver al contenedor |

Se instala con varios comandos de `apt-get` (el Homebrew de Ubuntu) que están en la lección. Después se prueba así:

```bash
docker run --rm --gpus all nvidia/cuda:12.4.1-base-ubuntu22.04 nvidia-smi
```

- `--gpus all`: "prestale todas las GPU a este contenedor".
- `nvidia/cuda:12.4.1-base-ubuntu22.04`: una imagen mínima con Ubuntu + CUDA 12.4.
- `nvidia-smi`: el comando de la 00.03 que muestra el estado de la GPU. Al ir después del nombre de la imagen, **reemplaza al `CMD`**.

**Qué se vería (aproximado):** la tabla de `nvidia-smi`, con el nombre de la GPU, la memoria usada y total, la versión del driver y la de CUDA. Si aparece, el puente funciona.

### A.2 · El Dockerfile, bloque por bloque (comparado con el mío)

```dockerfile
FROM --platform=linux/amd64 nvidia/cuda:12.4.1-devel-ubuntu22.04
```

- **Qué:** la base es Ubuntu 22.04 + CUDA 12.4 + compiladores. `devel` = versión con compiladores (para paquetes que se compilan, como flash-attn); `runtime` sería sin compiladores y más chica.
- **`--platform=linux/amd64`:** fuerza la versión para chips Intel/AMD (x86_64). Mi `hola-docker` era `arm64`. Se fuerza porque **PyTorch con CUDA solo existe para amd64**, y los servidores con NVIDIA casi siempre son amd64.
- **En mi Mac:** esta línea haría que se construya, pero **emulado** (lento) y **sin GPU**.

```dockerfile
ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONUNBUFFERED=1
```

- `ENV` define variables de entorno dentro de la imagen (como las de la 00.04).
- `DEBIAN_FRONTEND=noninteractive`: que `apt-get` no haga preguntas, porque durante el build no hay nadie para contestar y se quedaría trabado.
- `PYTHONUNBUFFERED=1`: que los `print` salgan al instante. Sirve para ver los logs de un entrenamiento en vivo.

```dockerfile
RUN apt-get update && apt-get install -y --no-install-recommends \
    software-properties-common git curl build-essential \
    && add-apt-repository -y ppa:deadsnakes/ppa \
    && apt-get update && apt-get install -y --no-install-recommends \
    python3.12 python3.12-venv python3.12-dev \
    && rm -rf /var/lib/apt/lists/*
```

- **Qué:** instala git, curl, compiladores (`build-essential`) y Python 3.12 (desde `deadsnakes`, un repositorio con versiones nuevas de Python para Ubuntu). Al final borra las listas de paquetes descargadas.
- **Por qué todo con `&&` en un solo `RUN`:** una sola capa. Si el `rm -rf` fuera en otro `RUN`, **la imagen no se achicaría**: las capas **solo suman**. Borrar en un piso de arriba hace que el archivo no se **vea**, pero sus bytes siguen guardados en el piso de abajo, y la imagen pesa la suma de todos los pisos. Borrando en el mismo `RUN`, la basura nunca queda guardada.
- `-y`: responder "sí" automáticamente. `--no-install-recommends`: no instalar extras sugeridos (imagen más chica).

```dockerfile
RUN update-alternatives --install /usr/bin/python python /usr/bin/python3.12 1
```

- Hace que el comando `python` apunte a `python3.12`. Es la misma idea que vimos con `which` y el PATH.

```dockerfile
RUN curl -sSL https://raw.githubusercontent.com/pypa/get-pip/3b73.../public/get-pip.py -o /tmp/get-pip.py \
    && echo "a341e1a4...  /tmp/get-pip.py" | sha256sum -c - \
    && python /tmp/get-pip.py \
    && rm /tmp/get-pip.py \
    && update-alternatives --install /usr/bin/pip pip /usr/local/bin/pip3.12 1
```

- **Qué:** baja el instalador de pip, **verifica su hash** con `sha256sum -c`, lo ejecuta y lo borra.
- **Por qué el hash:** seguridad. Si el archivo bajado no coincide con la huella esperada, el build se corta y no se ejecuta código adulterado. Es la misma idea que los hashes del `uv.lock` (00.06).

```dockerfile
RUN python -m pip install --no-cache-dir --upgrade pip setuptools wheel

RUN python -m pip install --no-cache-dir \
    torch==2.6.0+cu124 torchvision==0.21.0+cu124 torchaudio==2.6.0+cu124 \
    --index-url https://download.pytorch.org/whl/cu124
```

- **PyTorch compilado para CUDA 12.4** (`+cu124`), con **versión fijada** (`==`), bajado del servidor de PyTorch (`--index-url`).
- **Por qué en su propia capa:** pesa mucho y casi nunca cambia. Si después agrego una librería abajo, PyTorch sale de la caché.
- `--no-cache-dir`: pip no guarda copias de lo que baja, para que la imagen sea más chica.

```dockerfile
RUN python -m pip install --no-cache-dir \
    numpy pandas scikit-learn matplotlib jupyter \
    transformers datasets accelerate safetensors
```

- El resto de las librerías de IA.
- **Crítica:** **no tienen versión fijada**. Es el mismo problema que corregí en mi Dockerfile con `numpy==2.5.5`: si reconstruyo en unos meses, pueden salir otras versiones.

```dockerfile
WORKDIR /workspace
VOLUME ["/workspace", "/models"]
EXPOSE 8888
CMD ["python"]
```

| Línea | Qué hace |
|---|---|
| `WORKDIR /workspace` | Carpeta de trabajo |
| `VOLUME [...]` | Declara que `/workspace` y `/models` están pensadas para conectar volúmenes |
| `EXPOSE 8888` | **Solo documenta** que Jupyter usa el puerto 8888. **No abre la puerta**: eso lo hace `-p` |
| `CMD ["python"]` | Por defecto, abre Python |

**Algo que falta a propósito: no hay `COPY` del código.** Es un **dev container** (contenedor de desarrollo): el código entra por volumen, para editarlo en vivo sin reconstruir la imagen.

### A.3 · Mi Dockerfile vs el de CUDA

| | Mi `hola-docker` | El de CUDA (`ai-dev`) |
|---|---|---|
| Base | `python:3.12-slim` (Linux + Python) | `nvidia/cuda:...-devel` (Ubuntu + CUDA + compiladores) |
| Chip | `arm64` (el de mi Mac) | `amd64` forzado |
| Python | Viene en la base | Se instala a mano |
| Librerías | numpy (fijada) | PyTorch (fijado) + muchas sin fijar |
| Código | Entra con `COPY` (queda en la imagen) | Entra por volumen (dev container) |
| Tamaño | Chico | Varios GB |
| GPU | No | Sí, con `--gpus all` en un servidor NVIDIA |

### A.4 · Construir

```bash
docker build -t ai-dev -f phases/00-setup-and-tooling/07-docker-for-ai/code/Dockerfile .
```

- `-f`: indica dónde está el Dockerfile, porque acá no está en la carpeta actual.
- La primera vez tarda mucho (baja la base de CUDA y PyTorch) y la imagen pesa varios GB. Los builds siguientes usan las capas en caché.

### A.5 · Correr

```bash
docker run --rm -it --gpus all -v $(pwd):/workspace -v ~/models:/models ai-dev python -c "import torch; print(torch.cuda.is_available())"
```

| Parte | Qué hace |
|---|---|
| `--rm` | Borrar el contenedor al terminar |
| `-it` | Terminal interactiva, para poder escribir adentro |
| `--gpus all` | Prestarle la GPU |
| `-v $(pwd):/workspace` | Mi código, editable en vivo |
| `-v ~/models:/models` | La carpeta de modelos: los 14 GB de un 7B en fp16 no se bajan de nuevo |
| `ai-dev` | La imagen |
| `python -c "..."` | Reemplaza al `CMD`: en vez de abrir Python a secas, corre esa línea |

**Qué se vería (aproximado):** en el servidor con NVIDIA, `True`. En mi Mac, la misma imagen correría emulada y daría `False`, porque no hay GPU NVIDIA.

### A.6 · Jupyter dentro del contenedor

```bash
docker run --rm -it --gpus all -v $(pwd):/workspace -v ~/models:/models -p 8888:8888 ai-dev jupyter notebook --ip=0.0.0.0 --port=8888 --no-browser --allow-root
```

- `-p 8888:8888`: abre la puerta para entrar desde el navegador.
- `--ip=0.0.0.0`: **acepta conexiones de afuera del contenedor**. Si Jupyter escuchara solo en `localhost` ("esta misma máquina"), adentro del contenedor "esta máquina" es el contenedor mismo, y no se podría entrar desde afuera aunque esté el `-p`.
- `--no-browser`: no intenta abrir un navegador (adentro no hay pantalla). `--allow-root`: dentro del contenedor el usuario es `root`, y Jupyter por defecto no lo permite.

### A.7 · Comandos útiles en el día a día

| Comando | Para qué |
|---|---|
| `docker ps` | Ver qué contenedores están corriendo |
| `docker images` | Ver imágenes y su tamaño |
| `docker system prune -a` | **Limpieza general:** borra contenedores detenidos e imágenes sin usar. Recupera mucho disco, pero hay que volver a bajar lo borrado |
| `docker exec -it <id> nvidia-smi` | Ver el uso de la GPU **dentro** de un contenedor que está corriendo |
| `docker cp <id>:/workspace/results.csv ./results.csv` | Copiar un archivo del contenedor a la máquina |
| `docker logs -f <id>` | Ver lo que imprime un contenedor, en vivo (`-f` = seguir) |

---

## B · Docker Compose: varios contenedores juntos

**La escena:** mi agente RAG necesita **dos servicios corriendo juntos**: mi contenedor de desarrollo y **Qdrant**, la base de datos vectorial. Es el "momento 1" (usar herramientas de otros) combinado con el 2.

**Sin Compose:** dos `docker run` larguísimos, más crear una red para que se hablen, y acordarse del orden.
**Con Compose:** todo queda escrito en un archivo **YAML** (formato de configuración como el TOML de la 00.06, pero que usa **sangrías** para indicar qué va dentro de qué), y se levanta con un comando.

### B.1 · El archivo `docker-compose.yml`

```yaml
services:
  ai-dev:
    build:
      context: .
      dockerfile: Dockerfile
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: all
              capabilities: [gpu]
    volumes:
      - ../../../:/workspace
      - ~/models:/models
      - ~/datasets:/data
    ports:
      - "8888:8888"
    stdin_open: true
    tty: true
    command: jupyter notebook --ip=0.0.0.0 --port=8888 --no-browser --allow-root

  qdrant:
    image: qdrant/qdrant:v1.12.5
    ports:
      - "6333:6333"
      - "6334:6334"
    volumes:
      - qdrant_data:/qdrant/storage

volumes:
  qdrant_data:
```

### B.2 · Cada línea es un flag de `docker run` que ya conozco

| En `docker-compose.yml` | Equivale a | Qué hace |
|---|---|---|
| `services:` | — | La lista de contenedores del sistema |
| `ai-dev:` → `build: Dockerfile` | `docker build` | Construye la imagen de la parte A |
| `deploy: ... driver: nvidia` | `--gpus all` | Le presta la GPU |
| `volumes: - ../../../:/workspace` | `-v` | El repo, los modelos y los datos (afuera:adentro). `../../../` = subir tres carpetas, hasta la raíz del repo |
| `ports: - "8888:8888"` | `-p 8888:8888` | Jupyter, alcanzable desde el navegador |
| `stdin_open` + `tty` | `-it` | Terminal interactiva |
| `command: jupyter notebook ...` | Lo que va después de la imagen | Reemplaza al `CMD` |
| `qdrant:` → `image: qdrant/qdrant:v1.12.5` | `docker run qdrant/qdrant:v1.12.5` | Imagen ajena, bajada de Docker Hub, **con la etiqueta fijada** (bien hecho) |
| `ports: 6333, 6334` | `-p` | Las puertas de Qdrant |
| `qdrant_data:/qdrant/storage` | `-v`, pero distinto | **Volumen con nombre** (ver abajo) |
| `volumes: qdrant_data:` (abajo de todo) | — | Declara que ese volumen con nombre existe |

### B.3 · Dos tipos de volumen

| | Carpeta de la máquina (*bind mount*) | Volumen con nombre (*named volume*) |
|---|---|---|
| Ejemplo | `~/models:/models` · mi `"$(pwd)/salida":/salida` | `qdrant_data:/qdrant/storage` |
| El lado de afuera es | Una **ruta** de mi máquina | Un **nombre**, sin ruta |
| Quién lo administra | Yo (lo veo en Finder) | Docker (lo veo en la pestaña **Volumes** de Docker Desktop) |
| Uso típico | Código, modelos, datasets que quiero tocar | Datos internos de una base de datos |

### B.4 · Levantar todo

```bash
cd phases/00-setup-and-tooling/07-docker-for-ai/code
```

```bash
docker compose up -d
```

`-d` (*detached*) deja todo corriendo en segundo plano y devuelve la terminal.

**Qué se vería (aproximado):**

```
✔ Network code_default        Created
✔ Container code-qdrant-1     Started
✔ Container code-ai-dev-1     Started
```

**Lo más importante es la primera línea:** Compose crea una **red compartida** automáticamente (se llama `code_default` porque la carpeta se llama `code`). Dentro de esa red, **cada servicio se encuentra por su nombre**: desde `ai-dev`, la base de datos está en `http://qdrant:6333`. Es como agendar un contacto por nombre en vez de memorizar el número. **En producción, así se encuentran entre sí la API, la base de datos y el modelo.**

### B.5 · Probar la conexión

Entrar a una terminal dentro del contenedor `ai-dev`:

```bash
docker compose exec ai-dev bash
```

Ya adentro, consultarle a Qdrant por su nombre:

```bash
curl http://qdrant:6333/collections
```

**Qué se vería (aproximado):**

```
{"result":{"collections":[]},"status":"ok","time":0.0001}
```

La base existe y responde, pero está vacía: todavía no guardamos ningún vector. Desde Python sería:

```python
from qdrant_client import QdrantClient       # librería cliente de Qdrant

client = QdrantClient(host="qdrant", port=6333)  # "qdrant" = el nombre del servicio
print(client.get_collections())                  # lista las colecciones (vacía)
```

### B.6 · Apagar

```bash
docker compose down
```

Apaga y **borra los contenedores** y la red. El volumen `qdrant_data` **sobrevive**.

```bash
docker compose down -v
```

También **borra los volúmenes con nombre**, y con ellos **todos los datos de la base**. En el trabajo, este `-v` se usa con cuidado.

**Pregunta que no supe responder:** si hago `docker compose down` (sin `-v`) y al otro día `docker compose up -d`, ¿siguen estando los vectores?
**Respuesta:** **sí.** `down` borra los contenedores, no el volumen `qdrant_data`. Al otro día, `up -d` crea contenedores nuevos y limpios que se conectan **al mismo volumen**, donde estaban los datos. Es la misma idea que mi `resultados.txt`: **los datos viven afuera del contenedor y el contenedor es descartable.** Solo `down -v` borra los datos.

### B.7 · Comandos de Compose

| Comando | Qué hace | Equivalente sin Compose |
|---|---|---|
| `docker compose up -d` | Construye lo que falte y levanta todos los servicios en segundo plano | Varios `docker build` + `docker run` + crear la red |
| `docker compose exec <servicio> bash` | Abre una terminal dentro de un servicio que está corriendo | `docker exec -it <id> bash` |
| `docker compose down` | Apaga y borra contenedores y red (los volúmenes quedan) | Varios `docker rm` |
| `docker compose down -v` | Lo mismo, y además borra los volúmenes con nombre (**se pierden los datos**) | — |

---

## Ejercicios de la lección (para cuando tenga un servidor con NVIDIA)

1. Construir el Dockerfile y correr `python -c "import torch; print(torch.__version__)"` adentro. Debería empezar con `2.6.0`.
2. Levantar el stack de Compose y verificar que Qdrant responde desde `ai-dev` en `http://qdrant:6333/collections`.
3. Agregar `flask` al Dockerfile, reconstruir y levantar una API en el puerto 5000 con `-p 5000:5000`. El servidor tiene que escuchar en `host="0.0.0.0"` (por lo mismo que Jupyter).
4. Medir el tamaño con `docker images`, cambiar `devel` por `runtime` en el `FROM` y comparar.

**Nota:** el ejercicio 2 sin la parte de GPU sí podría hacerlo en mi Mac: Qdrant tiene imagen para `arm64`. Habría que sacar el bloque `deploy` y usar una imagen como la mía en lugar de la de CUDA.

---

## Preguntas para repasar (y charlar con el profe)

- ¿Qué parte de la GPU vive en el servidor y cuál viaja en la imagen?
- ¿Por qué el `rm -rf` va en el mismo `RUN` que el `apt-get install`?
- ¿Por qué `EXPOSE` no alcanza para entrar a Jupyter?
- ¿Por qué Jupyter necesita `--ip=0.0.0.0` dentro de un contenedor?
- ¿Por qué el dev container no tiene `COPY` del código?
- ¿Qué diferencia hay entre `~/models:/models` y `qdrant_data:/qdrant/storage`?
- ¿Cómo encuentra `ai-dev` a Qdrant?
- ¿Qué se pierde con `docker compose down` y qué con `docker compose down -v`?