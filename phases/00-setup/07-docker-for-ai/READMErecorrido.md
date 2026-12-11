# Recorrido A · Docker con GPU NVIDIA en un servidor (repaso)

> Repaso del 10 de diciembre de 2026, lección 00.07. **No lo corrí:** necesita un servidor Linux con GPU NVIDIA. Las salidas son aproximadas.

---

## Los 8 conceptos que hay que tener claros

| # | Concepto | Qué es | Metáfora |
|---|---|---|---|
| 1 | **Dockerfile** | La receta, escrita en texto | Receta en papel |
| 2 | **Imagen** | Lo que sale de `docker build`. No cambia | Vianda congelada |
| 3 | **Contenedor** | Una **instancia** de la imagen, corriendo (`docker run`) | Plato servido |
| 4 | **Capa** | Cada línea del Dockerfile. Las que no cambian se reusan (`CACHED`) | Pisos de una torta |
| 5 | **Motor** | El programa que construye imágenes y arma contenedores. `docker` es su control remoto | El cocinero |
| 6 | **Conectar al correr** | Lo que es de la máquina se conecta en el `docker run`: carpetas `-v`, puertos `-p`, GPU `--gpus all` | Puertas del departamento |
| 7 | **Driver vs CUDA** | Driver: en el servidor, maneja la placa. CUDA: en la imagen, lo usa PyTorch | Encargado del horno vs tus recetas |
| 8 | **Servidor + `ssh`** | Te conectás al servidor. Vos estás afuera; tu código corre adentro del contenedor | Teclado a distancia |

**Las palabras precisas:** del Dockerfile se **construye** (`build`) la imagen; de la imagen se **instancian** (`run`) los contenedores.

```
Dockerfile ──build──► imagen ──run──► contenedores (instancias)
```

---

## La escena

Trabajo en una empresa. Hay un **servidor Linux con GPU NVIDIA**, compartido por el equipo, y tengo que entrenar un modelo ahí.

**Por qué un servidor y no mi laptop:** entrenar un modelo grande no entra en la memoria de una laptop, o tardaría días.

**Por qué cada uno en su contenedor:** yo necesito PyTorch 2.6 + CUDA 12.4, y un compañero necesita PyTorch 2.1 + CUDA 11.8. Si se instalara todo directo en el servidor, instalar una versión rompería la otra: es el *dependency hell* de la 00.06, pero a nivel de sistema. Un `.venv` no alcanza, porque **CUDA no es un paquete de Python**. Con contenedores, cada uno trae su CUDA adentro de su imagen, y nadie toca el servidor.

| | Mi Mac | El servidor |
|---|---|---|
| Sistema | macOS | Linux |
| GPU | Apple (MPS) | NVIDIA (CUDA) |
| Chip | `arm64` | Casi siempre `amd64` |
| Docker | Docker Desktop + máquina Linux escondida | Directo: ya es Linux |
| Quién lo usa | Solo yo | Todo el equipo |

---

## Qué hay adentro del servidor (los 4 pisos)

```
┌──────────────────────── SERVIDOR (una computadora física) ────────────────────────┐
│   ┌─ contenedor MÍO ───────────┐        ┌─ contenedor de mi COMPAÑERO ─┐           │
│   │ PyTorch 2.6 + CUDA 12.4    │        │ PyTorch 2.1 + CUDA 11.8      │   ← 4     │
│   └────────────────────────────┘        └──────────────────────────────┘           │
│   Motor de Docker (el que crea y arma los contenedores)                     ← 3    │
│   Linux (el kernel) + driver de NVIDIA                                      ← 2    │
│   Hardware: CPU · memoria · disco · GPU NVIDIA                              ← 1    │
└────────────────────────────────────────────────────────────────────────────────────┘
```

**Por qué importa:** mi código vive en el piso 4 (donde yo tengo control), pero **la GPU está en el piso 1**, del otro lado de las paredes del contenedor. Hay que abrirle una puerta.

---

## Cómo llega la GPU al contenedor

**Por qué el contenedor no la ve:** está aislado. Por defecto no ve el hardware.

**Las dos partes del software de NVIDIA:**

| Pieza | Qué hace | Dónde vive | Por qué ahí |
|---|---|---|---|
| **Driver** | Habla con la placa física | En el **servidor** (uno solo) | Depende del hardware, no del proyecto |
| **CUDA** | Librerías que usa PyTorch para calcular en la GPU | **En cada imagen** | Cada proyecto necesita su versión |

**Regla:** el driver del servidor tiene que ser igual o más nuevo que el CUDA de la imagen.

**Quién abre la puerta:** **el motor**, al crear el contenedor, si le pido `--gpus all`. Es lo mismo que hace con `-v` (carpetas) y `-p` (puertos). El motor no sabe solo cómo conectar una GPU NVIDIA: el **NVIDIA Container Toolkit** es un **complemento** que se le instala una vez y le enseña a hacerlo.

```
Piso 4   [ mi contenedor ]
               ▲   puerta que abre el motor porque pedí --gpus all
Piso 3   Motor de Docker + NVIDIA Container Toolkit
               │
Piso 1   [ GPU ]
```

**Por qué la GPU se conecta al correr y no va en la imagen:** la imagen tiene que poder viajar a cualquier máquina, y la GPU es de la máquina donde corre.

| Va **en la imagen** (es del proyecto) | Se conecta **al correr** (es de la máquina) |
|---|---|
| CUDA, Python, PyTorch, librerías, código | GPU (`--gpus all`), carpetas (`-v`), puertos (`-p`) |

**Prueba de que funciona:**

```bash
docker run --rm --gpus all nvidia/cuda:12.4.1-base-ubuntu22.04 nvidia-smi
```

`nvidia/cuda:...` es una **imagen oficial de NVIDIA** de Docker Hub, que se usa solo para probar. `nvidia-smi` reemplaza al `CMD` y muestra la GPU. Si aparece la tabla con la GPU, la puerta funciona.

---

## "¿Estoy parado adentro del contenedor?" (mi duda)

**En general, no.** Estoy **afuera**, en la terminal del servidor, y le doy órdenes al motor. **Mi código corre adentro.** Ayer, en mi Mac, pasó lo mismo: nunca estuve adentro de `hola-docker`. El prompt siempre decía `matiasmendez@MacBook-Air...`.

| Paso | Qué hago | Dónde está mi terminal |
|---|---|---|
| 1 | `ssh` al servidor | En el servidor, afuera de los contenedores |
| 2 | `docker pull` o `docker build` | En el servidor |
| 3 | `docker run --gpus all ... python entrenar.py` | En el servidor. **El código corre adentro** y la salida me llega |

**`ssh` no tiene que ver con la imagen:** solo conecta mi terminal al servidor. Se ve en la lección de Linux.

**Si quiero estar adentro de verdad** (para probar cosas a mano):

```bash
docker run --rm -it --gpus all ai-dev bash
```

`bash` reemplaza al `CMD` y abre una terminal; `-it` la hace interactiva. El prompt cambia (algo como `root@a1b2c3:/workspace#`). Para salir: `exit`.

---

## ¿Pull o build?

- **`docker pull`:** si la empresa ya tiene la imagen armada en su registro. Es comprar la vianda hecha.
- **`docker build`:** si no existe una imagen con lo que necesito, escribo la receta y la cocino yo.

**Dato real:** existen imágenes que ya traen todo (como `pytorch/pytorch`: Linux + CUDA + Python + PyTorch), y muchos equipos parten de una así. Este Dockerfile arma todo a mano para controlar cada versión.

---

## El Dockerfile, línea por línea

**Por qué hace falta:** la base de NVIDIA trae **solo Linux + CUDA**. La receta agrega lo que falta.

```
Base de NVIDIA:   Linux + CUDA
+ herramientas y Python      ← porque la base no trae Python
+ PyTorch y librerías de IA  ← lo que usa mi código
= imagen lista para entrenar
```

Es como alquilar una cocina que solo trae el horno: igual hay que traer los utensilios y los ingredientes.

### 1 · La base

```dockerfile
FROM --platform=linux/amd64 nvidia/cuda:12.4.1-devel-ubuntu22.04
```

| Parte | Qué es | Por qué |
|---|---|---|
| `nvidia/cuda` | Imagen oficial de NVIDIA | Ya trae CUDA instalado |
| `12.4.1` | Versión de CUDA | **Para cambiar de CUDA (ej. 11.8), se cambia este tag**, y también la línea de PyTorch |
| `devel` | Con compiladores | Algunas librerías se compilan al instalarse. `runtime` no los trae y es más chica |
| `ubuntu22.04` | El Linux de adentro | |
| `--platform=linux/amd64` | Versión para chips Intel/AMD | Es el chip de los servidores con NVIDIA, y PyTorch con CUDA solo existe para él |

Es mi `FROM python:3.12-slim` de ayer, pero con otra base: "Linux + CUDA" en vez de "Linux + Python".

### 2 · Variables de entorno

```dockerfile
ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONUNBUFFERED=1
```

`ENV` crea variables de entorno (como las de la 00.04) que quedan guardadas en la imagen.

- **`DEBIAN_FRONTEND=noninteractive`:** que el instalador no haga preguntas. **Por qué:** el build es automático y no hay nadie frente al teclado. Si pregunta algo, se queda esperando para siempre. (Yo aposté "porque es de solo lectura", pero eso se refiere a la imagen ya terminada.)
- **`PYTHONUNBUFFERED=1`:** que los `print` se vean al instante. **Por qué:** en un entrenamiento de horas, quiero ver el progreso en vivo.

### 3 · Herramientas y Python

```dockerfile
RUN apt-get update && apt-get install -y --no-install-recommends \
    software-properties-common git curl build-essential \
    && add-apt-repository -y ppa:deadsnakes/ppa \
    && apt-get update && apt-get install -y --no-install-recommends \
    python3.12 python3.12-venv python3.12-dev \
    && rm -rf /var/lib/apt/lists/*
```

`apt-get` es el **Homebrew de Ubuntu**. Esta línea:

1. instala `git`, `curl` y compiladores (`build-essential`);
2. instala **Python 3.12**, porque la base de NVIDIA no lo trae (mi `python:3.12-slim` sí lo traía). `deadsnakes` es un repositorio con Pythons nuevos para Ubuntu;
3. borra archivos temporales (`rm -rf`), para que la imagen pese menos.

**Por qué todo con `&&` en un solo `RUN`:** una sola capa. Si el borrado fuera en otro `RUN`, la basura quedaría guardada en la capa anterior: la torta solo suma pisos, nunca los achica.

### 4 · Ajustes y pip

- `update-alternatives ...`: hace que `python` apunte a Python 3.12.
- `curl ... get-pip.py ... sha256sum -c`: instala `pip` **verificando su hash** antes de ejecutarlo. **Por qué:** seguridad. Si el archivo fue alterado, el build se corta. Es la misma idea que los hashes del `uv.lock`.

### 5 · PyTorch

```dockerfile
RUN python -m pip install --no-cache-dir \
    torch==2.6.0+cu124 torchvision==0.21.0+cu124 torchaudio==2.6.0+cu124 \
    --index-url https://download.pytorch.org/whl/cu124
```

| Parte | Por qué |
|---|---|
| `==2.6.0` | Versión fijada: reproducible |
| `+cu124` | Compilado para CUDA 12.4: **tiene que coincidir con el `FROM`** |
| `--index-url` | Las versiones para CUDA están en el servidor de PyTorch, no en PyPI |
| `--no-cache-dir` | No guardar copias de lo bajado: la imagen pesa menos |

**Por qué va en su propio `RUN`:** PyTorch pesa varios GB y casi nunca cambia; las otras librerías cambian más seguido. Si estuvieran juntas, agregar una librería reinstalaría PyTorch (minutos y GB). Separado, sale `CACHED`. **Regla: lo pesado y estable, arriba y en su propia capa.**

### 6 · Las otras librerías

```dockerfile
RUN python -m pip install --no-cache-dir \
    numpy pandas scikit-learn matplotlib jupyter \
    transformers datasets accelerate safetensors
```

**El error:** **ninguna tiene versión fijada.** Si se reconstruye en seis meses, salen otras versiones y algo puede romperse. Es el mismo error que corregí en mi Dockerfile con `numpy==2.5.5`.

### 7 · Las últimas líneas

```dockerfile
WORKDIR /workspace
VOLUME ["/workspace", "/models"]
EXPOSE 8888
CMD ["python"]
```

| Línea | Qué hace |
|---|---|
| `WORKDIR /workspace` | Carpeta de trabajo (como mi `/app`) |
| `VOLUME [...]` | Avisa que esas carpetas están pensadas para conectarles `-v` |
| `EXPOSE 8888` | **Solo avisa** que Jupyter usa el 8888. La puerta la abre `-p` al correr |
| `CMD ["python"]` | Si no pido otra cosa, abre Python |

### ¿Y el código? No hay `COPY`

El código tiene que estar adentro del contenedor para poder correrlo. Acá no se copia a la imagen: **entra por volumen** al correr (`-v $(pwd):/workspace`).

| | Con `COPY` (mi Dockerfile) | Con volumen (este) |
|---|---|---|
| Cambio una línea del código | Hay que hacer `docker build` de nuevo | Se ve al instante, sin reconstruir |
| Sirve para | Entregar el programa terminado | Desarrollar y probar |

Por eso se llama **dev container** (contenedor de desarrollo).

---

## Construir y correr

```bash
docker build -t ai-dev -f phases/00-setup-and-tooling/07-docker-for-ai/code/Dockerfile .
```

Igual que el mío, más `-f`, que indica dónde está el Dockerfile porque no está en la carpeta actual. La primera vez tarda bastante y la imagen pesa varios GB.

```bash
docker run --rm -it --gpus all -v $(pwd):/workspace -v ~/models:/models ai-dev python -c "import torch; print(torch.cuda.is_available())"
```

| Parte | Por qué |
|---|---|
| `--gpus all` | Abrir la puerta a la GPU |
| `-v $(pwd):/workspace` | Mi código entra por acá |
| `-v ~/models:/models` | Los modelos pesados (14 GB un 7B en fp16) no se bajan de nuevo |
| `python -c "..."` | Reemplaza al `CMD` |

En el servidor imprimiría `True`. En mi Mac, `False` (no hay GPU NVIDIA).

---

## Resumen: cada paso y por qué

| Paso | Qué hago | Por qué |
|---|---|---|
| 1 | `ssh` al servidor | Ahí están Linux y la GPU NVIDIA |
| 2 | (Una vez) instalar el NVIDIA Container Toolkit | Para que el motor sepa conectar la GPU a los contenedores |
| 3 | Escribir el Dockerfile: base NVIDIA → Python → PyTorch con CUDA → librerías | El entorno exacto del proyecto, sin tocar el servidor compartido |
| 4 | `docker build` | Convertir la receta en imagen |
| 5 | `docker run --gpus all -v ...` | Crear el contenedor con la GPU y mi código, y entrenar |

**Las 3 ideas para llevarme:**

1. **CUDA va en la imagen; el driver, en el servidor.**
2. **La GPU, las carpetas y los puertos se conectan al correr.**
3. **Lo pesado, arriba y en su propia capa. Versiones siempre fijadas.**