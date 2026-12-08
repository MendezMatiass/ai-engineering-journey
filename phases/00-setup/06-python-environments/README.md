# Lección 00.06: Python Environments

> Fase 00 (Setup & Tooling) del curso [AI Engineering from Scratch](https://aiengineeringfromscratch.com) · 8 de diciembre de 2026

## Qué hice

- Comprobé en vivo qué pasa con y sin un entorno virtual activado (`which`, `echo $PATH`, `ModuleNotFoundError`).
- Creé un **segundo entorno** con otra versión de numpy (1.26.4) y demostré que **no toca** el del curso (2.5.5): dos versiones conviviendo en la misma Mac.
- Armé un proyecto "como se hace en la vida real" con `uv init` + `uv add`, miré su `pyproject.toml` y su `uv.lock`.
- **Borré la caja y la reconstruí idéntica** con `uv sync`, solo a partir del lockfile (reproducibilidad).

---

## La idea central, en dos frases

1. **Aislamiento:** cada proyecto tiene su propia "caja de herramientas" (`.venv`), con su Python y sus librerías, para que las versiones de un proyecto no pisen las de otro.
2. **Reproducibilidad:** la caja **no** se sube a GitHub. Se suben la **lista de compras** (`pyproject.toml`) y el **ticket** (`uv.lock`), y quien clona el repo arma una caja idéntica con `uv sync`.

---

## Conceptos clave

| Concepto | Qué es |
|---|---|
| **Dependencia** | Una librería que tu código necesita para funcionar. Si `benchmark.py` hace `import torch`, torch es una dependencia. |
| **Dependency hell** | Con un solo Python para todo, en la carpeta de librerías entra **una sola versión** de cada una. Si el proyecto A necesita numpy 2.1 y el B numpy 1.26, instalar una rompe el otro, y así ida y vuelta. |
| **Entorno virtual (`.venv`)** | Una carpeta dentro del proyecto con **su propio Python y su propia carpeta de librerías**. La "caja de herramientas" del proyecto. |
| **PATH** | Variable de entorno con la lista de carpetas donde la terminal busca los comandos, **en orden**. Usa el **primero** que encuentra. |
| **Activar** | `source .venv/bin/activate` pone `.venv/bin` **primera** en el PATH. **No crea ni instala nada**: solo cambia el orden de búsqueda. |
| **Dependencia transitiva** | La dependencia de una dependencia. Pedí `anthropic` y vinieron `httpx2`, `pydantic`, etc., porque anthropic las necesita. |
| **`pyproject.toml`** | La **lista de compras**: lo que yo pedí, con versiones flexibles (`>=`). Formato TOML (secciones entre `[ ]`, `clave = valor`). |
| **`uv.lock` (lockfile)** | El **ticket**: cada paquete instalado (también los transitivos) con su versión **exacta**, de dónde salió y su huella digital (hash). Lo escribe `uv`; no se edita a mano. |
| **Reproducibilidad** | Que cualquiera, en cualquier computadora y en cualquier momento, pueda armar exactamente la misma caja. |
| **PyPI** | El "almacén" público de librerías de Python, de donde `uv` y `pip` descargan. |
| **Hash** | Huella digital de un archivo. Si alguien alterara el archivo, la huella no coincidiría y `uv` se negaría a instalarlo. |

### Crear la caja ≠ usar la caja

| Momento | Comando | Cuándo | Qué hace |
|---|---|---|---|
| **Crear** | `uv venv` (o `uv init` + `uv add`) | **Una vez** por proyecto | Crea la carpeta `.venv` con su Python |
| **Usar** | `source .venv/bin/activate` | **Cada sesión**, en cada terminal nueva | Pone la caja primera en el PATH |
| **Dejar de usar** | `deactivate` (o cerrar la terminal) | Al cambiar de proyecto | Restaura el PATH anterior |

### La activación es de la terminal, no de la carpeta

- `cd` cambia **dónde estoy parado**.
- `source .venv/bin/activate` cambia **el PATH** (qué caja uso).

Son independientes: si activo la caja del curso y hago `cd` a otra carpeta, **sigo usando la caja del curso**. El cartel `(nombre)` del prompt me avisa cuál está activa. Por eso el notebook de la 00.05 funcionaba desde el repo personal con el `.venv` del curso.

### De dónde sale el PATH

1. **PATH base (permanente):** zsh lo arma al abrir la terminal leyendo archivos de configuración (`/etc/paths`, `~/.zprofile`, `~/.zshrc`). Ahí, por ejemplo, Homebrew agrega `/opt/homebrew/bin` y el instalador de `uv` agregó `~/.local/bin`.
2. **Cambio temporal:** el script `activate` guarda una copia del PATH y pone `.venv/bin` adelante; `deactivate` restaura la copia. Solo vale en esa ventana.

---

## El proceso completo, paso a paso

Partí de la carpeta del curso, con su caja activada (como en cada sesión):

```
cd ~/ai-engineering/ai-engineering-from-scratch && source .venv/bin/activate
```

### Paso 1: ver qué numpy tiene la caja del curso

```
python -c "import numpy; print(numpy.__version__)"
```

- **Por qué:** para tener un número de referencia y comprobar al final que nadie lo tocó. `python -c` corre una línea de Python sin crear un archivo.
- **Resultado:** `2.5.5`

### Paso 2: crear una carpeta para el experimento, afuera de los repos

```
mkdir ~/ai-engineering/prueba-entornos
```

```
cd ~/ai-engineering/prueba-entornos
```

- **Por qué:** para no ensuciar ni el repo del curso ni el mío.
- **Lo que noté:** el `(ai-engineering-from-scratch)` **siguió** en el prompt después del `cd`. La activación viaja con la terminal, no con la carpeta.

### Paso 3: mirar el PATH con la caja activada

```
echo $PATH
```

- **Por qué:** para ver la lista de carpetas donde la terminal busca, en orden (separadas por `:`).
- **Resultado:** la **primera** era `/Users/matiasmendez/ai-engineering/ai-engineering-from-scratch/.venv/bin`, puesta ahí por el `source .venv/bin/activate` del principio de la sesión. La segunda, `~/.local/bin`, es donde vive `uv`.

### Paso 4: desactivar y ver qué Python queda

```
deactivate
```

```
which python3
```

```
python3 -c "import numpy; print(numpy.__version__)"
```

- **Por qué:** para ver qué pasa **sin ninguna caja**.
- **Error útil:** la primera vez el `deactivate` no se llegó a correr. `which python3` seguía mostrando `.../ai-engineering-from-scratch/.venv/bin/python3` y numpy daba `2.5.5`. Las dos pistas: el prompt **todavía** decía `(ai-engineering-from-scratch)`, y `which` mostraba `.venv` en la ruta. Ese es justamente el diagnóstico que hay que hacer siempre.
- **Resultado (ya desactivado):** desapareció el cartel del prompt, `which python3` → `/usr/bin/python3` (el Python que viene con la Mac) y:

```
ModuleNotFoundError: No module named 'numpy'
```

- **Por qué falla:** numpy **no desapareció**. Sigue en la caja del curso. Lo que cambió es **qué Python estoy usando**: el del sistema, donde nunca instalé numpy.

| | Caja activa | `which python3` | numpy |
|---|---|---|---|
| Antes | la del curso | `.../.venv/bin/python3` | 2.5.5 ✅ |
| Después de `deactivate` | ninguna | `/usr/bin/python3` | no existe ❌ |

> **Regla:** si aparece `ModuleNotFoundError` con una librería que **sé** que instalé, lo primero es sospechar del Python equivocado: mirar el prompt y correr `which python`. (Primo del `NameError` de la 00.05: `NameError` = no existe una **variable**; `ModuleNotFoundError` = no está la **librería** en **este** Python).

### Paso 5: crear una caja nueva

```
uv venv
```

- **Por qué:** para tener una segunda caja, independiente, en `prueba-entornos/.venv`.

### Paso 6: activarla y comprobar

```
source .venv/bin/activate
```

```
which python
```

```
python --version
```

- **Por qué:** importa **dónde estoy parado**: se activa la `.venv` de la carpeta actual. Después confirmo con `which` y miro la versión de Python, porque la numpy vieja no funciona con cualquier Python.
- **Resultado:** prompt con `(prueba-entornos)`, `which python` → `/Users/matiasmendez/ai-engineering/prueba-entornos/.venv/bin/python`, `Python 3.12.15` (`uv` reusó el Python que ya había descargado en la 00.01).

### Paso 7: instalar una versión vieja de numpy en la caja nueva

```
uv pip install numpy==1.26.4
```

```
python -c "import numpy; print(numpy.__version__)"
```

- **`uv pip install`:** instala en la caja activa, y mucho más rápido que `pip`. Las cajas creadas con `uv venv` **no traen `pip` adentro**: un `pip` a secas podría encontrar en el PATH un `pip` de **afuera** de la caja e instalar en el lugar equivocado.
- **`==`:** "**exactamente** esta versión". Sin `==` se instala la última.
- **Resultado:** `1.26.4`.

### Paso 8: la prueba del aislamiento

```
deactivate
```

```
cd ~/ai-engineering/ai-engineering-from-scratch && source .venv/bin/activate
```

```
python -c "import numpy; print(numpy.__version__)"
```

- **Resultado:** `2.5.5`. **Dos versiones de numpy en la misma Mac, cada una en su caja, sin pisarse.** Eso es lo que resuelve el entorno virtual.
- Para volver a una caja: ir a la carpeta del proyecto y activar ahí. (También se puede activar desde cualquier lado con la ruta completa al `activate`, pero lo habitual es lo primero).

### Paso 9: crear un proyecto "de verdad" con `uv init`

```
deactivate
```

```
cd ~/ai-engineering/prueba-entornos
```

```
uv init mi-proyecto-ia
```

```
cd mi-proyecto-ia
```

```
ls -a
```

- **Por qué:** así se arranca un proyecto en el mundo real. Desactivo primero porque `uv` va a crear y usar la caja propia del proyecto.
- **Resultado:** `.git`, `.gitignore`, `.python-version`, `README.md`, `pyproject.toml`, `src`. **No hay `.venv`**: `uv init` arma la receta, pero todavía no cocina la caja.

| Archivo | Qué es |
|---|---|
| `.git` | `uv init` ya creó un repositorio git (lo que antes hacía con `git init`) |
| `.gitignore` | Ya viene con `.venv` adentro |
| `.python-version` | Qué versión de Python usa el proyecto |
| `README.md` | Vacío, para describir el proyecto |
| `src` | Carpeta para el código |
| `pyproject.toml` | **La lista de compras** |

### Paso 10: mirar la lista de compras recién creada

```
cat pyproject.toml
```

- `requires-python = ">=3.12"`: necesita Python 3.12 o más nuevo.
- `dependencies = []`: **lista vacía**, todavía no pedí ninguna librería.
- `authors`: `uv` lo sacó de mi configuración de git (00.02).
- `[project.scripts]` y `[build-system]`: sirven para empaquetar y publicar el proyecto como librería. Por ahora no importan.

### Paso 11: agregar dependencias con `uv add`

```
uv add numpy anthropic
```

```
ls -a
```

`uv add` hace **tres cosas de una**:
1. Anota las librerías en `pyproject.toml` (la lista de compras).
2. Crea la caja `.venv` si no existe e instala ahí.
3. Genera o actualiza `uv.lock` (el ticket).

**Lo que mostró la salida:**
- `Creating virtual environment at: .venv` → **aparecieron `.venv` y `uv.lock`**.
- **Pedí 2 librerías y se instalaron 18**: `httpx2`, `pydantic`, `anyio`, `idna`... Las trajo `anthropic`, que las necesita (por ejemplo, `httpx2` hace los pedidos HTTP que en la 00.04 hice a mano con `urllib`). Son las **dependencias transitivas**, en vivo.
- Tardó ~100 ms porque `uv` guarda un **caché** de lo que ya descargó.

### Paso 12: ver cómo cambió la lista de compras

```
cat pyproject.toml
```

```toml
dependencies = [
    "anthropic>=2.18.0",
    "numpy>=2.5.5",
]
```

- Están **solo las 2 que pedí**, no las 18: la lista tiene lo que **yo** decidí.
- Formato **`>=`** ("esta versión o más nueva"): flexible a propósito, para que `uv` pueda combinar versiones compatibles. Justamente por eso hace falta el ticket, que congela todo.

### Paso 13: espiar el ticket

```
head -40 uv.lock
```

(`head -40` muestra solo las primeras 40 líneas; `cat` muestra todo y `tail`, las últimas).

- Hay un bloque `[[package]]` por **cada** paquete: las **18**, no solo las 2.
- `version = "2.18.0"`: versión **exacta**, sin `>=`.
- `source`: de dónde se bajó (PyPI).
- `dependencies` dentro de `anthropic`: **quién trajo a quién**. Y `anyio` tiene sus propias dependencias (`idna`): un árbol genealógico.
- `hash`: huella digital para seguridad.

### Paso 14: la prueba de reproducibilidad (borrar y reconstruir)

Simulo ser otra persona que clonó el repo: sin caja, solo con la receta.

```
rm -rf .venv
```

```
ls -a
```

```
uv sync
```

```
source .venv/bin/activate
```

```
python -c "import anthropic, numpy; print(anthropic.__version__, numpy.__version__)"
```

- **`rm -rf`** borra la carpeta con todo su contenido, **sin papelera**. Antes de correrlo hay que confirmar que el prompt termina en la carpeta correcta (`mi-proyecto-ia`).
- **`uv sync`** = "sincronizá la caja con el ticket": lee `uv.lock` e instala **exactamente** eso. No elige versiones: las copia.
- **Resultado:** `2.18.0 2.5.5`. **Caja idéntica a la que borré.** Va a ser igual hoy, dentro de un año o en otra computadora.

---

## Qué se sube a GitHub

| Archivo | Analogía | ¿Se sube? | Por qué |
|---|---|---|---|
| `.venv/` | La caja de herramientas | ❌ No (va al `.gitignore`) | Pesa entre 200 MB y 2 GB, y tiene rutas (`/Users/matiasmendez/...`) y programas compilados para **mi** Mac |
| `pyproject.toml` | La lista de compras | ✅ Sí | Dice qué necesita el proyecto |
| `uv.lock` | El ticket | ✅ Sí | Garantiza versiones idénticas para todos |

---

## Cuadro de comandos de la lección

### Crear y usar una caja

| Comando | Qué hace | Cuándo |
|---|---|---|
| `uv venv` | Crea la caja (`.venv`) en la carpeta actual | Una vez por proyecto |
| `source .venv/bin/activate` | Pone la caja primera en el PATH | Cada sesión |
| `deactivate` | Saca la caja del PATH | Al cambiar de proyecto |

### Diagnosticar: ¿qué Python estoy usando?

| Comando | Qué hace | Qué mirar |
|---|---|---|
| (el prompt) | `(nombre)` adelante = caja activa | Primer vistazo |
| `which python` | Qué `python` encontró la terminal | Si la ruta tiene `.venv`, estoy en la caja |
| `echo $PATH` | La lista de carpetas donde busca, en orden | La primera gana |
| `python --version` | Versión de Python de la caja activa | |
| `python -c "import numpy; print(numpy.__version__)"` | Qué versión de una librería ve **este** Python | `ModuleNotFoundError` → sospechar del Python equivocado |

### Instalar librerías

| Comando | Qué hace | Cuándo |
|---|---|---|
| `uv pip install numpy` | Instala la última versión en la caja activa | Pruebas rápidas, sin `pyproject.toml` |
| `uv pip install numpy==1.26.4` | Instala **exactamente** esa versión | Cuando hace falta una versión puntual |

### Proyectos reales

| Comando | Qué hace | Cuándo |
|---|---|---|
| `uv init nombre` | Crea el proyecto (`pyproject.toml`, `.gitignore`, git...). **No crea la caja** | Al empezar un proyecto |
| `uv add numpy anthropic` | Anota en `pyproject.toml` + crea la caja si falta + instala + actualiza `uv.lock` | Para sumar una librería |
| `uv sync` | Arma o actualiza la caja para que coincida **exactamente** con `uv.lock` | Después de clonar un repo, o si borré la caja |

### Mirar archivos

| Comando | Qué muestra |
|---|---|
| `cat archivo` | El archivo entero |
| `head -40 archivo` | Las primeras 40 líneas |
| `ls -a` | Todo, incluidos los ocultos (los que empiezan con `.`) |
| `rm -rf carpeta` | Borra la carpeta y todo su contenido, **sin papelera** |

---

## Lo que menciona la lección y no hicimos (para saber que existe)

- **`venv` de Python (sin `uv`):** `python3 -m venv .venv` + `pip install`. Hace lo mismo, pero más lento. Sirve donde no se puede instalar `uv`.
- **conda:** otro gestor de entornos que además instala cosas que **no son Python** (por ejemplo, el toolkit de CUDA). Se usa en clusters compartidos o cuando una librería lo pide. **Regla:** si un entorno es de conda, todo se instala con conda; mezclar `pip install` adentro rompe su control de dependencias.
- **CUDA mismatch:** en máquinas con GPU NVIDIA, el PyTorch instalado tiene que estar compilado para una versión de CUDA compatible con el driver (`nvidia-smi` vs `torch.version.cuda`). **En mi Mac no aplica:** uso MPS (00.03).
- **Dependencias opcionales** en `pyproject.toml` (`[project.optional-dependencies]`): grupos que se instalan solo si se piden, por ejemplo `uv pip install -e ".[torch]"`.
- **Estrategia por fase:** el curso recomienda un `.venv` liviano compartido para las fases 0–3 (el que ya tengo) y cajas separadas más adelante, cuando haya librerías que choquen entre sí.
- **`env_setup.sh`:** el script del curso que crea y verifica la caja base. La mía ya existía desde la 00.01.

---

## Errores y dudas que tuve

- **"¿Por qué el entorno sigue activado si me fui de la carpeta?"** → La activación es de la terminal (cambia el PATH), no de la carpeta. `cd` no toca el PATH.
- **"¿Dónde configuramos el PATH con la ruta del `.venv`?"** → Lo hice yo al principio de la sesión, con `source .venv/bin/activate`. Hay que separar **crear** la caja (una vez, `uv venv`, en la 00.01) de **activarla** (cada sesión).
- **El `deactivate` que no se corrió:** `which python3` seguía mostrando la ruta del `.venv`. Lo detecté por el prompt y por `which`.
- **`ModuleNotFoundError` con numpy "instalado":** no era que faltara numpy, era que estaba usando el Python del sistema (`/usr/bin/python3`).

---

## Cómo reproducir el experimento

```
mkdir ~/ai-engineering/prueba-entornos
```

```
cd ~/ai-engineering/prueba-entornos
```

```
uv init mi-proyecto-ia
```

```
cd mi-proyecto-ia
```

```
uv add numpy anthropic
```

```
uv run python -c "import anthropic, numpy; print(anthropic.__version__, numpy.__version__)"
```

(`uv run` corre un comando dentro de la caja del proyecto **sin necesidad de activarla**: es otra forma habitual de trabajar con `uv`).