# 00.07 · Docker for AI

> Lección 7 de la Fase 00 (Setup & Tooling) del curso [AI Engineering from Scratch](https://aiengineeringfromscratch.com).
> Fecha: 9 de diciembre de 2026 · Equipo: MacBook Air M5 (Apple Silicon) · Docker Desktop 4.102.0

**Qué construí:** una imagen de Docker propia (`hola-docker`) con Python 3.12 + numpy y un script mío, que corre en un contenedor Linux y guarda su resultado en mi Mac a través de un volumen.

**Archivos de esta carpeta:**

| Archivo | Qué es |
|---|---|
| `hola_docker.py` | Script que dice en qué sistema corre, con qué versiones, y hace un producto punto |
| `Dockerfile` | La "receta" para construir la imagen |
| `salida/resultados.txt` | El archivo que escribió el contenedor a través del volumen |
| `recorrido-trabajo-real.md` | Cómo se usa Docker en un trabajo real con GPU NVIDIA (Dockerfile de CUDA y Docker Compose). Solo lectura: no corre en Mac |

---

## Por qué en Mac no construí el Dockerfile del curso

El Dockerfile de la lección está pensado para PCs con **GPU NVIDIA** (CUDA). En un Mac con Apple Silicon:

- no hay CUDA (NVIDIA), así que el contenedor no tendría GPU;
- PyTorch con CUDA solo existe para chips Intel/AMD (`amd64`), así que correría **emulado** y lento;
- bajaría varios GB para nada.

El propio texto de la lección dice que en Mac la GPU se usa **sin Docker**, con MPS (como en la 00.03). Por eso:

1. construí un Dockerfile **chico y propio** que sí tiene sentido en mi Mac;
2. el Dockerfile de CUDA y Docker Compose los **reconstruí leyendo**, paso a paso, en `recorrido-trabajo-real.md`.

---

## Conceptos clave

| Término | Qué significa |
|---|---|
| **Docker** | Herramienta que mete en una "caja" todo lo que un programa necesita (sistema operativo, herramientas, Python, librerías, código) para que corra igual en cualquier máquina |
| **Kernel del sistema operativo** | La parte central del sistema: habla con el hardware (CPU, memoria, disco, red) y decide qué proceso corre. **No es el kernel de Jupyter** (00.05): solo comparten el nombre ("núcleo") |
| **Darwin** | El nombre del kernel de macOS |
| **Contenedor** | Un **proceso aislado** que ve su propio sistema de archivos y su propia red, pero **comparte el kernel** de la máquina. Es una **instancia** de una imagen |
| **Máquina virtual** | Una computadora entera simulada, **con su propio kernel**. Más aislada, pero pesada y lenta para arrancar |
| **Dockerfile** | Archivo de texto con las instrucciones para construir una imagen. Es la receta. Va a git |
| **Imagen** | El resultado de construir el Dockerfile. Es de **solo lectura** y se puede copiar a cualquier máquina. No va a git |
| **Capa (layer)** | Cada instrucción del Dockerfile genera una capa. Docker las guarda en caché y reusa las que no cambiaron |
| **Etiqueta (tag)** | El nombre de la versión de una imagen, como `python:3.12-slim`. Si no ponés ninguna, es `:latest` |
| **Docker Hub** | Como GitHub, pero para imágenes. Bajar una imagen = **pull** |
| **Registro** | Un depósito de imágenes. Docker Hub es el público; las empresas tienen los suyos privados |
| **Digest** | La huella digital (`sha256:...`) de una imagen exacta. Como el hash del `uv.lock` |
| **Docker client** | El comando `docker` de la terminal: el "control remoto" |
| **Docker daemon / motor** | El programa que hace el trabajo de verdad, en segundo plano. *Daemon* = programa que corre en segundo plano |
| **Docker Desktop** | La app de Mac que levanta una **máquina Linux escondida**, porque los contenedores necesitan un kernel Linux y macOS no lo es |
| **Volumen** | Una carpeta compartida entre la máquina y el contenedor. Lo que se escribe ahí sobrevive cuando el contenedor se borra |
| **Puerto** | Número que indica **qué programa** de una máquina recibe una conexión. Como el interno de un teléfono |
| **Código de salida** | Número que devuelve un programa al terminar: `0` = terminó bien; otro número = error |
| **Contexto de build** | La carpeta de la que Docker puede tomar archivos para los `COPY` (el `.` de `docker build`) |
| **`.dockerignore`** | El `.gitignore` de Docker: archivos que no se mandan como contexto al construir |

---

## Parte 1 · ¿Qué problema resuelve Docker?

### Lo que el `.venv` no cubre

En la 00.06, la "caja de herramientas" (`.venv`) resolvió las **librerías de Python**. Pero un proyecto de IA depende también de cosas **afuera de Python**: el sistema operativo, librerías del sistema en C, **CUDA**, compiladores. Nada de eso entra en el `.venv` ni en el `uv.lock`.

**Ejemplo:** mi compañero tiene el mismo `uv.lock` que yo y corre `uv sync`, pero el programa igual falla porque su máquina tiene CUDA 11.8 y mi código necesita CUDA 12.4. `uv sync` no lo arregla: **el `uv.lock` solo anota paquetes de Python**, y CUDA no es un paquete de Python, es software del sistema. **Docker sí lo arregla**, porque CUDA viaja **adentro de la imagen**.

Docker es la misma idea que el `.venv`, un nivel más arriba: no le paso a mi compañero "la lista de compras", le paso **la cocina entera, ya armada**.

### Contenedor vs máquina virtual: el edificio

- El **kernel** es la estructura del edificio y sus servicios (luz, agua, ascensor).
- Una **máquina virtual** es construir **otra casa entera**, con servicios propios: muy aislada, pero pesada, y tarda minutos.
- Un **contenedor** es un **departamento en el mismo edificio**: paredes y muebles propios (archivos, Python, librerías), pero **la misma luz y agua** (el kernel). Arranca en segundos.

| | `.venv` (00.06) | Contenedor (Docker) | Máquina virtual |
|---|---|---|---|
| Aísla | Librerías de Python | Sistema de archivos, herramientas, Python, librerías, red | Todo, incluido el kernel |
| Kernel | El de tu máquina | **Comparte** el de la máquina | **Uno propio** |
| Arranque | Instantáneo | Segundos | Minutos |
| Analogía | Caja de herramientas | Departamento | Casa aparte |

**En Mac:** los contenedores necesitan un kernel **Linux**, y macOS no es Linux. Docker Desktop levanta una máquina virtual Linux chiquita, escondida, y los contenedores viven ahí. En un servidor Linux de una empresa no hace falta.

---

## Parte 2 · Dockerfile, imagen y contenedor

### Los tres momentos (lo más importante de la lección)

**El Dockerfile no ejecuta nada ni crea instancias: es solo la receta, un texto.**

```
1. Escribir el Dockerfile   →  la receta en papel
2. docker build             →  cocinar y congelar = IMAGEN (vianda congelada)
3. docker run               →  servir un plato = CONTENEDOR (recién ahí corre el script)
```

- **Dockerfile = la receta escrita.** Va a git, como el `pyproject.toml`.
- **Imagen = la vianda congelada.** Se arma una vez con `docker build`. No se modifica (solo lectura). Es idéntica en cualquier máquina.
- **Contenedor = la vianda servida en un plato.** De la misma vianda se sirven muchos platos, y lo que le hagas a un plato no cambia la vianda.

| Mundo `uv` (00.06) | Mundo Docker | Qué es |
|---|---|---|
| `pyproject.toml` + `uv.lock` | `Dockerfile` | Instrucciones escritas. **Van a git** |
| `uv sync` | `docker build` | Construir siguiendo las instrucciones |
| `.venv` | **Imagen** | El resultado construido. **No va a git** |
| Activar y correr Python | `docker run` → **contenedor** | Usarlo |

### Las capas (la torta)

Cada instrucción del Dockerfile es un **piso de la torta**. Docker guarda cada piso en caché. Si cambiás una línea, se rehace **ese piso y todos los de abajo**; los de arriba se reusan.

**Regla de producción:** primero lo que cambia poco (sistema, librerías) y **al final tu código**, que cambia todo el tiempo. Así cada build rehace solo el último piso y tarda segundos. Con el orden al revés, reinstalaría todo (en IA, PyTorch son varios GB) cada vez que tocás una coma.

### Pregunta que me hice: ¿un archivo creado adentro de un contenedor sobrevive?

Si un contenedor crea `resultados.csv` y después se borra, otro contenedor nuevo de la misma imagen **no lo tiene**. Yo aposté que sí, y estaba mal:

- la imagen es **de solo lectura**: nada de lo que pasa en un contenedor la modifica;
- el contenedor escribe en una **capa fina de escritura propia**, que se va con él;
- el contenedor nuevo arranca de la vianda limpia.

Es a propósito: **cada contenedor arranca siempre igual**. Lo que hay que conservar va a un volumen (parte 3).

---

## Parte 3 · Volúmenes y puertos: las puertas entre la caja y la Mac

| Puerta | Flag | Para qué | Ejemplo en IA |
|---|---|---|---|
| Volumen | `-v afuera:adentro` | Que los archivos sobrevivan y se compartan | Modelos, datasets, resultados, código |
| Puerto | `-p afuera:adentro` | Llegar desde la Mac a un programa que corre adentro | Jupyter (8888), una API que sirve un modelo |

**La regla de los dos: `afuera:adentro`.** Izquierda = mi Mac. Derecha = el contenedor.

- `-v ~/resultados:/salida` se lee "mi carpeta `~/resultados` **se ve adentro como** `/salida`".
- `-p 8888:8888` se lee "el puerto 8888 de mi Mac lleva al 8888 del contenedor".

**Por qué importan los volúmenes en IA:** un modelo de 7B parámetros en fp16 ocupa 7.000 millones × 2 bytes = **14 GB** (00.03). No lo querés dentro de la imagen ni bajarlo cada vez: lo dejás en `~/models` y se lo prestás al contenedor.

**Error que cometí dos veces:** pensar que el archivo aparece en `/salida` de mi Mac. **En mi Mac no existe `/salida`**: es el nombre del lado de adentro. Es **el mismo archivo con dos nombres**:

| Visto desde | Ruta |
|---|---|
| Adentro del contenedor | `/salida/resultados.txt` |
| Mi Mac | `.../07-docker-for-ai/salida/resultados.txt` |

---

## Para qué sirve esto en el trabajo de un AI engineer

### El ciclo de vida de una imagen

```
 MI MAC                         REGISTRO                     SERVIDOR / NUBE
┌─────────────┐  docker push  ┌──────────────────┐ docker pull ┌──────────────────────┐
│ Dockerfile  │ ────────────► │ Docker Hub o el  │ ──────────► │ docker run → 1, 2 o  │
│ docker build│               │ registro privado │             │ 50 contenedores      │
│ → imagen    │               │ de la empresa    │             │ (instancias)         │
└─────────────┘               └──────────────────┘             └──────────────────────┘
```

Es el circuito de git (escribís, `push`, otro hace `pull`), pero lo que viaja es **la cocina entera**.

### Los 4 momentos en que lo usaría (con mi proyecto estrella: el agente de datos abiertos de Argentina)

1. **Usar herramientas de otros sin instalarlas.** El agente necesita una **base de datos vectorial** (guarda textos convertidos en vectores y busca los más parecidos con producto punto / similitud coseno, 00.01; la conversión de texto a vector se ve en las Fases 05 y 11). Con Docker es un comando: `docker run -p 6333:6333 qdrant/qdrant`. Cuando no la uso, la borro y la Mac queda limpia.
2. **Empaquetar MI programa.** El agente terminado (una API en Python) va en una imagen. Quien lo despliega solo hace `docker run`. **Es lo que hice en chiquito en el Build It.**
3. **Entrenar en una GPU alquilada.** Llevo la imagen con CUDA a una máquina NVIDIA en la nube y el entorno es idéntico. (Ver `recorrido-trabajo-real.md`, parte A.)
4. **Escalar.** Si el agente se usa mucho, se levantan 10 contenedores iguales de la misma imagen. Por eso importa que cada contenedor arranque limpio y que los datos vayan a volúmenes o a una base de datos.

| Situación | Sin Docker | Con Docker |
|---|---|---|
| Probar una base de datos | Instalar y configurar en la Mac | `docker run`, y la borro cuando termino |
| Pasarle el agente a otro | "Instalá Python 3.12, después uv, después…" | "Corré esta imagen" |
| Entrenar en la nube | Reconstruir el entorno a mano allá | La misma imagen |
| Más usuarios | Configurar más servidores a mano | Más instancias de la misma imagen |

---

## Build It · El proceso, paso a paso

### Paso 1 · ¿Está Docker instalado?

```bash
docker --version
```

**Salió:** `command not found: docker`. No lo tenía.

### Paso 2 · Instalar Docker Desktop

```bash
brew install --cask docker-desktop
```

**Por qué `--cask`:** Homebrew instala *formulae* (programas de terminal, como `gh` o `uv`) y *casks* (apps con ventana, como VS Code). Docker Desktop es una app. **Ojo:** el nombre actual es `docker-desktop`; la lección dice `docker`, que es el nombre viejo.

**Salió** (final):

```
==> Linking Binary 'docker' to '/usr/local/bin/docker'
==> Linking Binary 'docker-compose' to '/usr/local/cli-plugins/docker-compose'
🍺  docker-desktop was successfully installed!
```

Las líneas `Linking` crean accesos directos. El importante es `/usr/local/bin/docker`: el comando `docker`, en una carpeta que ya está en el PATH (00.06).

**Clave:** el comando `docker` es solo el **control remoto**. El que trabaja es el **motor**, que recién arranca al abrir la app.

### Paso 3 · Abrir Docker Desktop

```bash
open -a Docker
```

Acepté el acuerdo (gratis para uso personal y educativo), elegí la configuración recomendada y salteé el inicio de sesión.

**Cómo supe que estaba listo:** abajo a la izquierda decía **"Engine running"**. La barra mostraba **RAM 0.56 GB** aunque no había contenedores: es la máquina Linux escondida. Del menú me importan **Containers** (platos), **Images** (viandas) y **Volumes**.

### Paso 4 · Primer contenedor

**Docker Hub** es el GitHub de las imágenes. Bajar una imagen se dice **pull**.

```bash
docker run hello-world
```

**Mi predicción:** que no la iba a encontrar (✅) y que la primera línea iba a ser una versión de Python (❌).

**Salió:**

```
Unable to find image 'hello-world:latest' locally
latest: Pulling from library/hello-world
58dee6a49ef1: Pull complete
c3bdf82c34d1: Download complete
Digest: sha256:d773b3043ff195081ca084bcc8fa6864d64eb87ae53025ef26286eb397ef89f9
Status: Downloaded newer image for hello-world:latest

Hello from Docker!
...
 1. The Docker client contacted the Docker daemon.
 2. The Docker daemon pulled the "hello-world" image from the Docker Hub.
    (arm64v8)
 3. The Docker daemon created a new container from that image ...
 4. The Docker daemon streamed that output to the Docker client ...
```

| Línea | Qué significa |
|---|---|
| `hello-world:latest` | `:latest` es la etiqueta: si no ponés ninguna, Docker usa "la última" |
| `Pulling from library/hello-world` | La baja de Docker Hub |
| `58dee6a49ef1: Pull complete` | Las piezas de la imagen, principalmente capas |
| `Digest: sha256:...` | Huella digital de la imagen exacta |
| `(arm64v8)` | Bajó la versión para el chip de mi Mac (ARM) |

Los 4 pasos: el **client** (mi control remoto) le habló al **daemon** (el motor) → el motor bajó la imagen → creó un contenedor y lo corrió → me mandó lo que imprimió. Al terminar de imprimir, el contenedor se detuvo.

### Paso 5 · Correrlo otra vez

```bash
docker run hello-world
```

**Mi predicción:** no la iba a bajar de nuevo, porque "ya quedó registrada". ✅ Con palabras precisas: **la imagen quedó guardada localmente** en el almacén del motor. Como la caché de `uv`.

**Salió:** directo `Hello from Docker!`, sin `Unable to find` ni `Pulling`.

**Detalle fino:** el texto sigue diciendo "pulled the image from the Docker Hub" aunque no bajó nada, porque es **texto fijo** que imprime el programa de adentro. Lo que hizo Docker de verdad son las líneas **antes** de `Hello from Docker!`. Hay que distinguir lo que dice **Docker** de lo que imprime **el programa dentro del contenedor**.

### Paso 6 · ¿Cuántos contenedores hay?

`docker ps` lista los contenedores que están corriendo (*process status*). Con `-a` (*all*) muestra también los que terminaron.

```bash
docker ps -a
```

**Salió:**

```
CONTAINER ID   IMAGE         COMMAND    CREATED              STATUS                          PORTS     NAMES
c7532c03086e   hello-world   "/hello"   About a minute ago   Exited (0) About a minute ago             naughty_vaughan
96ddb8d592ab   hello-world   "/hello"   3 minutes ago        Exited (0) 3 minutes ago                  eager_haibt
```

| Columna | Qué significa |
|---|---|
| `CONTAINER ID` | Identificador único (como el hash corto de un commit) |
| `IMAGE` | De qué imagen se creó |
| `COMMAND` | Qué programa ejecuta al arrancar (`/hello`) |
| `STATUS` | `Exited (0)` = terminó, y el `0` es el código de salida: terminó bien |
| `PORTS` | Vacío: no abrimos puertas de red |
| `NAMES` | Nombre al azar que pone Docker si no le das uno |

**Lo importante:** **2 contenedores de 1 sola imagen**, y ninguno se borró: quedaron detenidos. **`docker run` siempre crea un contenedor nuevo**, nunca reabre uno anterior.

### Paso 7 · Limpiar

`docker rm` (*remove*) borra contenedores detenidos (por nombre o ID). Para borrar imágenes es otro comando: `docker rmi`.

```bash
docker rm eager_haibt naughty_vaughan
```

**Salió:** los dos nombres, uno por línea. **Mi predicción:** se borran las instancias. ✅ La **imagen** `hello-world` sigue en la Mac.

### Paso 8 · `--rm`: que se borre solo

```bash
docker run --rm hello-world
```

**Duda que tuve:** la salida es **idéntica** y no entendía qué cambiaba. La diferencia no se ve en la salida, sino **después**:

```bash
docker ps -a
```

Solo aparece la fila de títulos, sin contenedores: el nuevo se borró solo al terminar.

### Paso 9 · Mi script, primero en la Mac (para comparar)

```bash
mkdir -p ~/ai-engineering/ai-engineering-journey/phases/00-setup/07-docker-for-ai
```

`hola_docker.py` (lo escribí yo):

```python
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
```

```bash
cd ~/ai-engineering/ai-engineering-journey/phases/00-setup/07-docker-for-ai
```

```bash
source ~/ai-engineering/ai-engineering-from-scratch/.venv/bin/activate
```

```bash
python hola_docker.py
```

**Salió:**

```
Sistema: Darwin arm64
Python: 3.12.15
numpy: 2.5.5
Producto punto: 32
No hay /salida: no guardo nada
```

### Paso 10 · El Dockerfile

```dockerfile
# Base: una imagen oficial con Linux + Python 3.12, versión liviana
FROM python:3.12-slim

# Instalar numpy dentro de la imagen
RUN pip install numpy

# Carpeta de trabajo dentro del contenedor (como hacer cd, y la crea si no existe)
WORKDIR /app

# Copiar tu script de la Mac a la imagen
COPY hola_docker.py .

# Qué se ejecuta cuando arranca el contenedor
CMD ["python", "hola_docker.py"]
```

**Línea por línea**, imaginando que armo una computadora nueva para un compañero:

| Línea | Qué hace | Cuándo pasa | Lo mismo en mi Mac |
|---|---|---|---|
| `FROM python:3.12-slim` | Arrancá de una compu que ya trae Linux y Python 3.12 | Al construir | Tener Python instalado |
| `RUN pip install numpy` | **Ejecutá este comando** mientras armás la compu | Al construir | `uv pip install numpy` |
| `WORKDIR /app` | Creá la carpeta `/app` y pará ahí | Al construir | `mkdir /app` + `cd /app` |
| `COPY hola_docker.py .` | Copiá mi script a esa carpeta (el `.` es `/app`) | Al construir | Copiar un archivo |
| `CMD ["python", "hola_docker.py"]` | Dejá una **nota pegada**: "cuando prendan esta compu, corran esto" | **Al correr** | `python hola_docker.py` |

**`RUN` vs `CMD` (clave):**

- **`RUN`** se ejecuta **una sola vez, al construir**. Lo que instala queda guardado en la imagen.
- **`CMD`** **no se ejecuta al construir**. Queda anotado y se ejecuta **cada vez** que hago `docker run`. Por eso `hello-world` imprimía en cada `run`: su `CMD` era `/hello` (columna `COMMAND`).

Las líneas con `#` en un **archivo** Dockerfile son comentarios válidos. El problema del `#` era solo escribir comandos en la terminal zsh.

### Paso 11 · Construir la imagen

```bash
docker build -t hola-docker .
```

| Parte | Qué significa |
|---|---|
| `docker build` | "Cociná siguiendo el Dockerfile y congelá el resultado": crea la **imagen** |
| `-t hola-docker` | La etiqueta del tupper: el nombre, para después decir `docker run hola-docker` |
| `.` | De qué carpeta toma los ingredientes (la actual): ahí busca el `Dockerfile` y el `hola_docker.py` del `COPY` |

**Este comando no corre el script.** Solo arma la imagen. La primera vez bajó la base `python:3.12-slim`. Para ver las imágenes guardadas: `docker images`.

### Paso 12 · Correr el script en un contenedor

```bash
docker run --rm hola-docker
```

**Mi predicción:** "lo mismo que en la Mac, es la gracia del contenedor, ¿no?". **Salió:**

```
Sistema: Linux aarch64
Python: 3.12.16
numpy: 2.5.5
Producto punto: 32
No hay /salida: no guardo nada
```

| | En mi Mac | En el contenedor | ¿Igual? |
|---|---|---|---|
| Sistema | `Darwin arm64` | `Linux aarch64` | ❌ |
| Python | `3.12.15` | `3.12.16` | ❌ |
| numpy | `2.5.5` | `2.5.5` | ✅ (de casualidad) |

**Lo que aprendí:** **la gracia del contenedor no es ser igual a mi Mac. Es ser igual a sí mismo en cualquier máquina.** Adentro hay otro mundo: Linux en vez de macOS, y el Python que trae la imagen base. Esa misma imagen da `Linux`, `3.12.16`, `2.5.5` en cualquier Mac o servidor.

- `aarch64` y `arm64` son el mismo tipo de chip, con el nombre que usa cada sistema.
- numpy dio igual **de casualidad**: `pip install numpy` sin versión instala la última de hoy. Dentro de unos meses podría salir otra (el problema de "lista de compras vs ticket" de la 00.06). Lo corregí en el paso 14.
- Tenía el `.venv` activado y no importó: **la caja de Python de la Mac no entra al contenedor.**

### Paso 13 · Abrir la puerta: volumen

```bash
mkdir salida
```

```bash
docker run --rm -v "$(pwd)/salida":/salida hola-docker
```

`$(pwd)` la terminal lo reemplaza por la ruta completa de la carpeta actual (Docker necesita rutas completas). Se lee **afuera** (`mi-carpeta/salida`) **:** **adentro** (`/salida`).

**Mi predicción:** que el archivo iba a estar en `/salida` de mi Mac. ❌ (Ver "Error que cometí dos veces" en la parte 3.)

**Salió:**

```
...
Producto punto: 32
Guardé /salida/resultados.txt
```

```bash
cat salida/resultados.txt
```

```
producto punto = 32
```

El script, adentro, dice `/salida/resultados.txt` (nombre de adentro). Yo lo leí desde la Mac como `salida/resultados.txt` (nombre de afuera). **El contenedor ya no existe (`--rm`), pero el archivo sí.** Es lo que se hace con modelos, datasets y resultados en el trabajo real.

### Paso 14 · Fijar numpy y ver las capas en acción

Cambié en el Dockerfile:

```dockerfile
RUN pip install numpy==2.5.5
```

```bash
docker build -t hola-docker .
```

**Mi predicción:** "va a reusar solo el 1, los demás no". ✅ **Salió** (resumido):

```
[+] Building 4.8s (9/9) FINISHED
 => CACHED [1/4] FROM docker.io/library/python:3.12-slim@sha256:5b5fe805...
 => [2/4] RUN pip install numpy==2.5.5      2.2s
 => [3/4] WORKDIR /app                      0.0s
 => [4/4] COPY hola_docker.py .             0.0s
 => => naming to docker.io/library/hola-docker:latest
```

- Solo `[1/4] FROM` dice **`CACHED`**. El `RUN` cambió, así que se rehizo ese piso **y todos los de abajo** (`WORKDIR` y `COPY`), aunque no los toqué.
- `load .dockerignore` → `transferring context: 2B`: no tengo `.dockerignore`.
- Quedó como `hola-docker:latest`, porque no le puse etiqueta.

---

## Cuadro de comandos (agrupados por para qué sirven)

| Para qué | Comando | Qué hace |
|---|---|---|
| **Instalar y verificar** | `brew install --cask docker-desktop` | Instala la app Docker Desktop |
| | `open -a Docker` | Abre la app (arranca el motor) |
| | `docker --version` | Versión del comando `docker` |
| **Imágenes** | `docker build -t nombre .` | Construye una imagen desde el Dockerfile de la carpeta actual |
| | `docker images` | Lista las imágenes guardadas y su tamaño |
| | `docker rmi nombre` | Borra una imagen |
| **Contenedores** | `docker run imagen` | Crea un contenedor **nuevo** y lo corre |
| | `docker run --rm imagen` | Igual, pero el contenedor se borra solo al terminar |
| | `docker run -v afuera:adentro imagen` | Con volumen (carpeta compartida) |
| | `docker run -p afuera:adentro imagen` | Con puerto (puerta de red) |
| | `docker ps` | Contenedores corriendo ahora |
| | `docker ps -a` | Todos, también los terminados |
| | `docker rm nombre` | Borra un contenedor detenido |
| **Terminal** | `cat archivo` | Muestra el contenido de un archivo |
| | `$(pwd)` | Se reemplaza por la ruta completa de la carpeta actual |

---

## Mis dudas (y sus respuestas)

- **¿El Dockerfile ejecuta el script o crea instancias?** No: es solo la receta. `docker build` crea la imagen y `docker run` crea la instancia (contenedor) y ejecuta el `CMD`.
- **¿Tengo que correr `docker` en la misma terminal donde lo instalé?** No: cualquier terminal sirve y no hay nada que activar. La única condición es que Docker Desktop esté abierto ("Engine running").
- **¿Qué cambia `--rm` si la salida es igual?** Lo que pasa después: el contenedor no queda en `docker ps -a`.
- **¿Para qué sirve todo esto en un trabajo real?** Ver "Los 4 momentos" y `recorrido-trabajo-real.md`.

## Errores y aprendizajes

- **Confundir el lado de adentro con el de afuera del volumen** (dos veces). `/salida` no existe en la Mac. Regla: `afuera:adentro`, la izquierda es la Mac.
- **Pensar que un archivo creado en un contenedor sobrevive.** Sin volumen, se va con el contenedor.
- **Pensar que el contenedor da lo mismo que la Mac.** Da lo mismo **en cualquier máquina**, no lo mismo que la Mac.
- **La lección dice `brew install --cask docker`:** el nombre actual es `docker-desktop`.

## Para repasar

- Los tres momentos: Dockerfile → build (imagen) → run (contenedor).
- `RUN` (al construir) vs `CMD` (al correr).
- `-v afuera:adentro`: dónde queda el archivo en la Mac.
- El orden de las capas: librerías antes que el código.