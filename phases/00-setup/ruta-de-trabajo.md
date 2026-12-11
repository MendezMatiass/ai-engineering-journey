# Ruta de trabajo: cómo se conecta la Fase 00

Un recorrido de trabajo real que une todas las lecciones de la Fase 00. Cada paso arranca con **un problema** y después muestra el comando que lo resuelve.

## La escena

Entrás a una startup. Tu líder te dice:

> "Necesitamos un modelo que lea reseñas de películas y diga si son positivas o negativas. Entrenalo en una GPU alquilada y dejalo listo para que lo use otro equipo."

Cómo aprende el modelo es tema de la Fase 02. **Todo lo que rodea al entrenamiento es la Fase 00.**

## Los 3 lugares

```
  TU MAC                    GITHUB                  SERVIDOR CON GPU
  (preparás y probás)  ──push──►  (el repo)  ──clone──►  (entrenás de verdad)
        ▲                                                     │
        └──────────────── rsync (traés resultados) ───────────┘
```

## La ruta en una tabla

| Etapa | Dónde | Lo esencial | Lecciones |
|---|---|---|---|
| 1 | Mac | Repo + `uv` + editor | 02, 06, 08 |
| 2 | Mac | Datos explorados, divididos con seed, en un script | 09, 05 |
| 3 | Mac | Probar en chiquito, gratis | 03, 10 |
| 4 | Mac | Dockerfile: la receta del entorno | 07 |
| 5 | Mac → GitHub | Push | 02 |
| 6 | Servidor | Entrar, verificar GPU y disco, clonar, construir | 11, 03, 07 |
| 7 | Servidor | tmux + `docker run --gpus all -v` + log | 10, 07 |
| 8 | Servidor | Diagnosticar: log → disco, proceso, memoria, permisos | 11, 10 |
| 9 | Servidor → Mac | `rsync`, Hub, README, **apagar** | 10, 09, 02 |

---

## Etapa 1: armar el proyecto (Mac)

| Problema | Comando / acción | Por qué | Lección |
|---|---|---|---|
| Necesito guardar el código con historial | Repo en GitHub + `git clone` | Volver atrás si rompo algo; el servidor lo baja de ahí | 00.02 |
| Librerías con versiones fijas | `uv init` → `uv add datasets torch` | `pyproject.toml` = lista de compras, `uv.lock` = ticket: todos instalan exactamente lo mismo | 00.06 |
| No subir basura ni datos pesados | `.gitignore` con `.venv`, `.env`, `datos/`, `*.pt` | GitHub no es para datos ni modelos; el `.env` tiene claves | 00.02, 00.09 |
| Código prolijo y errores marcados | VS Code + Black + Ruff + `.vscode/extensions.json` | El que clona recibe las mismas herramientas | 00.08 |

## Etapa 2: los datos (Mac)

| Problema | Comando / acción | Por qué | Lección |
|---|---|---|---|
| Necesito reseñas etiquetadas | Buscar en el Hub → `load_dataset("rotten_tomatoes")` | No juntar a mano lo que ya existe; queda en caché | 00.09 |
| No sé qué tiene adentro | En un notebook: `print(ds)`, `ds["train"][0]`, leer filas a mano | Splits, filas, columnas, un ejemplo; encontrar etiquetas dudosas | 00.05, 00.09 |
| Entrenar, ajustar y evaluar | Train / validation / test con **seed fija** | El modelo nunca ve el test; la seed da la misma división siempre | 00.09 |
| No recalcular | Guardar en Parquet en `datos/` | Más liviano y rápido que CSV; `datos/` está ignorada | 00.09 |
| El servidor no tiene a nadie que apriete ▶ | Pasarlo a `preparar_datos.py` (antes: Restart + Run All) | Explorar en notebook, entregar en script | 00.05 |

Los datos **no se suben**: el servidor corre el mismo script y los genera.

## Etapa 3: probar en chiquito (Mac)

La GPU alquilada se paga por hora. Los errores se descubren en la Mac, gratis.

| Problema | Comando / acción | Por qué | Lección |
|---|---|---|---|
| ¿Corre de punta a punta? | `train.py` con `.select(range(200))` y una época | No busco un buen modelo, busco que no se rompa | 00.09 |
| Usar la GPU del Mac | `device = "mps"` | En el servidor es `"cuda"`; es lo único que cambia | 00.03 |
| Ver qué pasó, aunque falle | `python train.py > train.log 2>&1` → `tail` → `grep loss` | El log guarda todo, errores incluidos | 00.10 |
| ¿Qué GPU alquilo? | Parámetros × bytes × ~4 | Si necesita 20 GB, no alquilo una de 16 GB | 00.03 |

## Etapa 4: Docker (Mac)

**Por qué:** el servidor tiene otro sistema (Ubuntu), otra GPU (NVIDIA/CUDA) y otras cosas instaladas. `uv.lock` fija las librerías, pero no el sistema ni CUDA. Docker mete la cocina entera en una caja.

| Problema | Acción | Por qué | Lección |
|---|---|---|---|
| Receta del entorno completo | Dockerfile: `FROM` imagen con CUDA → `COPY pyproject.toml uv.lock` → `RUN uv sync` → `COPY` código → `CMD python train.py` | Todo adentro | 00.07 |
| No reinstalar PyTorch por cada cambio | Librerías antes que el código | Capas: lo que no cambió sale `CACHED` | 00.07 |
| Que no cambie sola | Versiones fijas en el `FROM` (no `latest`) | Misma receta, mismo plato | 00.07 |
| No meter basura | `.dockerignore` con `.venv`, `datos/`, `.env` | Imagen liviana y sin claves | 00.07 |

La imagen con CUDA **no se construye en la Mac**: en la Mac se escribe la receta; se construye en el servidor.

## Etapa 5: subir (Mac → GitHub)

`git status` → `git add` → `git commit` → `git push`.

## Etapa 6: entrar al servidor y dejarlo listo

Un Ubuntu vacío, solo terminal.

| Problema | Comando | Por qué | Lección |
|---|---|---|---|
| Entrar | `ssh matias@servidor` | Mi terminal, los comandos corren allá | 00.10 |
| ¿Dónde caí? | `pwd`, `whoami`, `cat /etc/os-release` | Saber dónde estoy parado | 00.11 |
| ¿Tengo la GPU que pagué? | `nvidia-smi` | Si no está, reclamo antes de que corran las horas | 00.03 |
| ¿Me entra todo? | `df -h` (columna `Avail`) | Modelo + datos + checkpoints | 00.11 |
| Faltan programas | `sudo apt update` → `sudo apt install -y tmux htop` | Viene pelado; no soy root, uso `sudo` | 00.11 |
| Traer el proyecto | `cd ~` → `git clone ...` | El home es mi lugar; el código viene de GitHub | 00.11, 00.02 |
| *Permission denied* | `ls -l` → `chmod +x script.sh` | Falta la `x` | 00.11 |
| Armar la cocina | `docker build -t resenas .` | Acá sí se construye la imagen con CUDA | 00.07 |

**En el trabajo:** `nvidia-smi` primero. Cada minuto sin GPU lo pagás igual.

## Etapa 7: entrenar sin que se corte

| Problema | Comando | Por qué | Lección |
|---|---|---|---|
| Si se corta el `ssh`, muere todo | `tmux new -s train` | La sesión vive en el servidor | 00.10 |
| La imagen con CUDA nunca se probó | Corrida cortita primero | Si falla, que falle en 1 minuto | etapa 3 |
| El contenedor no ve la GPU | `--gpus all` | El motor le abre la puerta a la GPU | 00.07 |
| Lo que guarda el contenedor se pierde | `-v $(pwd):/workspace` | El modelo queda en una carpeta del servidor | 00.07 |
| Revisar todo después | `> train.log 2>&1` | Salida normal y errores al archivo | 00.10 |
| Me quiero ir | `Ctrl+B`, después `d` | Me desconecto; sigue entrenando | 00.10 |

```
docker run --gpus all -v $(pwd):/workspace resenas > train.log 2>&1
```

A la vuelta: `tail -f train.log` (¿sigue vivo?), `grep loss train.log` (¿aprende?), `nvidia-smi` (¿la GPU trabaja?).

## Etapa 8: cuando algo sale mal

Primero, siempre: **leer el log** (`tail train.log`). El error dice cuál de estos es.

| Problema | Diagnóstico | Solución |
|---|---|---|
| *No space left on device* | `df -h` → `du -sh ~/.cache checkpoints/` | `rm -rf` de checkpoints viejos (sin papelera: revisar el camino) |
| Se colgó | `ps aux \| grep python` (o `docker ps`) | `kill PID`; si no responde, `kill -9 PID` (o `docker stop`) |
| *CUDA out of memory* | `nvidia-smi` | Bajar el tamaño del batch |
| *Permission denied* | `ls -l` | `chmod +x` |

## Etapa 9: traer resultados y apagar

| Problema | Acción | Por qué | Lección |
|---|---|---|---|
| Quiero el modelo y el log en la Mac | `rsync -avz --progress matias@servidor:~/proyecto/modelo.pt ./` | Archivo grande: si se corta, retoma | 00.10 |
| ¿El modelo va a GitHub? | No: al Hub de Hugging Face | GitHub es para código | 00.09 |
| Que quede registro | README con resultados + push | Se ve qué hice y qué salió | 00.02 |
| El servidor sigue cobrando | **Apagarlo** | Olvidarse cuesta plata | 00.03 |

Para cerrar el pedido: con `modelo.pt` se arma **la segunda imagen**, la de uso, y esa es la que se le da al otro equipo.

---

## Mis dudas

**¿Para qué alguien querría nuestra imagen si todavía no entrenamos?**
Nadie: la primera imagen es para nosotros, para que el servidor entrene igual que la Mac. Hay dos imágenes:

| Imagen | Qué tiene | Para quién |
|---|---|---|
| De entrenamiento | Entorno + código para entrenar | Para nosotros (el servidor) |
| De uso | Entorno + modelo entrenado + programa que responde "positiva" / "negativa" | Para el otro equipo |

**¿Se comparte el contenedor?**
No: se comparte la **imagen** (o su receta). El contenedor lo crea cada uno con `docker run`. Se comparte la receta con el Dockerfile en el repo (`docker build`) o la imagen ya hecha en un registro (`docker push` / `docker pull`).

**¿En el paso 8 de la etapa 6 instanciamos la imagen que probamos en la Mac?**
No. `docker build` **construye** la imagen (receta → vianda congelada); `docker run` la **instancia** (→ plato servido), en la etapa 7. Y en la Mac no se probó la imagen, sino el **script** `train.py` sin Docker: la imagen con CUDA nace en el servidor. Por eso, la corrida cortita al principio de la etapa 7.

**¿Qué es un script?**
Un archivo `.py` que se ejecuta de principio a fin con `python archivo.py`, sin que nadie apriete nada. El notebook es para explorar; el script, para entregar y correr en un servidor.