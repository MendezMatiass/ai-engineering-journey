# 00.10 · Terminal & Shell

Los trucos de terminal que se usan todos los días en IA. Un entrenamiento dura horas: hay que dejarlo corriendo, vigilarlo y buscar cosas en sus logs sin abrir el archivo entero.

## Conceptos clave

| Concepto | Qué es | Metáfora |
|---|---|---|
| **Pipe** `\|` | Pasa la salida de un comando como entrada del siguiente | Cañería |
| **Redirección** `>` / `>>` | Manda la salida a un archivo: `>` lo **pisa**, `>>` **agrega al final** | Arrancar la hoja vs seguir escribiendo abajo |
| **Salida normal y errores** | Todo programa tiene dos canales; `2>` manda los errores y `2>&1` los junta con la salida | — |
| **Log** | Archivo donde un programa anota lo que va pasando (épocas, loss, warnings) | Bitácora |
| **Época / loss** | Una vuelta del entrenamiento / el error del modelo (baja si aprende). Se ve en serio en la Fase 02. | — |
| **tmux** | Sesión de terminal que sigue viva aunque cierres la ventana o se corte el `ssh`, con paneles | Dejar la tele prendida en otra habitación |
| **htop** | Monitor de CPU, memoria y procesos en la terminal | Monitor de Actividad |
| **Swap** | Disco usado como RAM cuando la RAM no alcanza. Es lento. | — |
| **Alias** | Apodo para un comando largo, guardado en `~/.zshrc` | — |

## Lo que hice, paso a paso

### 1. Crear un log de entrenamiento falso

```
for i in $(seq 1 100); do echo "epoch $i loss: $(echo "scale=4; 1/$i" | bc)"; done > fake_train.log
```

Simula 100 épocas en las que el loss baja (es 1 dividido la época). **En pantalla no aparece nada** porque `>` manda todo al archivo.

```
tail -5 fake_train.log
epoch 96 loss: .0104
...
epoch 100 loss: .0100
```

`tail -5` muestra las últimas 5 líneas: el error bajó hasta 0,01.

### 2. Sacar solo los números con pipes

```
grep "loss" fake_train.log | awk '{print $NF}' | head -5
1.0000
.5000
.3333
.2500
.2000
```

| Parte | Qué hace |
|---|---|
| `grep "loss" fake_train.log` | Deja solo las líneas con "loss" |
| `awk '{print $NF}'` | De cada línea, la **última palabra** (`$NF` = último campo) |
| `head -5` | Solo las primeras 5 |

**Mi duda: ¿no era más fácil escribir solo el número desde el principio?** Para el ejemplo, sí. Pero en la vida real **el log no lo escribo yo**: lo escribe el programa o una librería, mezclado con fechas, warnings y checkpoints. **En el trabajo, el log se guarda completo y se filtra con pipes según lo que busques en ese momento.**

El típico del trabajo: `python train.py > train.log 2>&1` guarda todo, incluidos los errores si el entrenamiento se rompe.

### 3. tmux (lo probé y lo dejé)

`brew install tmux`, `tmux new -s practica` y dividí la pantalla con `Ctrl+B` y después `%`. Me resultó un lío y lo corté: salí con `Ctrl+B` y `d` (*detach*) y lo cerré con `tmux kill-session -t practica`.

**Lo que me tengo que llevar:** tmux sirve para que un entrenamiento largo **siga corriendo aunque cierre la terminal o se corte el `ssh`**, y para volver después (`tmux attach -t nombre`). Lo retomo cuando alquile una GPU.

Los atajos van en **dos tiempos**: `Ctrl+B`, soltar, y después la tecla.

### 4. htop: mirar mi propia Mac

`brew install htop`, `htop` y salir con `q`. Lo que vi:

| Parte | Mi valor | ¿Bien? |
|---|---|---|
| Núcleos 0 a 9 | Entre 0 y 50% | ✅ |
| Load average | 1,84 (de 10 núcleos) | ✅ |
| Mem | 13,2 de 16 GB | 🟡 macOS usa la RAM libre como caché |
| **Swap** | **12,6 de 14 GB** | ⚠️ La RAM no alcanza: Docker Desktop, Chrome, Notion, 4 días sin reiniciar |
| **Proceso WebKit** | **97,6% de CPU, 9 h** | ⚠️ Una página trabada de alguna app de Apple |

Qué hacer: cerrar Docker Desktop cuando no lo use, reiniciar cada tanto y buscar la app trabada en el Monitor de Actividad.

**En el trabajo:** si un entrenamiento anda lento, lo primero es mirar con htop si otro proceso se come la CPU o la memoria.

### 5. Alias para arrancar cada sesión

```
echo "alias curso='cd ~/ai-engineering/ai-engineering-from-scratch && source .venv/bin/activate'" >> ~/.zshrc
source ~/.zshrc
```

- **`>>` y no `>`**: `~/.zshrc` ya tiene la configuración de Homebrew y uv (mi PATH). Con `>` la borraba entera.
- `source` recarga la configuración sin abrir otra terminal.
- `tail -3 ~/.zshrc` muestra que la última línea es la del alias.

Ahora escribo **`curso`** y quedo en la carpeta del curso con la caja activa.

## Leído: trabajar con una GPU alquilada

| Comando | Para qué |
|---|---|
| `ssh usuario@ip` | Conectar la terminal al servidor |
| `scp archivo usuario@ip:~/carpeta/` | Copiar un archivo (ida o vuelta) |
| `rsync -avz ./datos/ usuario@ip:~/datos/` | Sincronizar una carpeta entera; solo manda lo que cambió |
| `ssh -L 8888:localhost:8888 usuario@ip` | Ver en mi navegador un Jupyter del servidor (como `-p` de Docker, a través de `ssh`) |
| `nohup comando > log 2>&1 &` | Dejar algo de fondo sin tmux (no se puede volver a ver, solo leer el log) |
| `nvidia-smi` / `watch -n1 nvidia-smi` | Ver la GPU NVIDIA (en la Mac no existe) |

**En el trabajo:** `rsync` para subir código y datos → `ssh` para entrar → tmux para lanzar el entrenamiento → me desconecto → al otro día `scp` para traer los resultados.

## Cuadro de comandos

| Para qué | Comando |
|---|---|
| Últimas / primeras N líneas | `tail -N archivo` / `head -N archivo` |
| Seguir un archivo en vivo | `tail -f archivo` |
| Filtrar líneas | `grep "texto" archivo` |
| Última palabra de cada línea | `awk '{print $NF}'` |
| Contar líneas | `wc -l` |
| Encadenar | `comando1 \| comando2` |
| Guardar (pisa / agrega) | `> archivo` / `>> archivo` |
| Guardar todo, errores incluidos | `> archivo 2>&1` |
| tmux: nueva / salir / volver / listar / cerrar | `tmux new -s n` / `Ctrl+B d` / `tmux attach -t n` / `tmux ls` / `tmux kill-session -t n` |
| Monitor | `htop` (salir con `q`) |
| Buscar un comando viejo | `Ctrl+R` y escribir parte |
| Cancelar lo que corre | `Ctrl+C` |
| Recargar la configuración | `source ~/.zshrc` |