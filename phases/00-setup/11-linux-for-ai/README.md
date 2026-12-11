# 00.11 · Linux for AI

**Fecha:** 11 dic 2026
**De qué trata:** una guía de supervivencia para cuando entre a un servidor con GPU. Casi siempre es Ubuntu, y solo hay terminal: sin Finder ni ventanas.
**Por qué importa:** si no sé moverme ahí, pago horas de GPU mientras busco en Google cómo hacer algo básico.

## Cómo practiqué sin servidor

Abrí un **Ubuntu real dentro de Docker**:

```
docker run -it --rm ubuntu bash
```

| Parte | Qué hace |
|---|---|
| `ubuntu` | La imagen (la primera vez se descarga) |
| `bash` | El programa que corre adentro: la terminal |
| `-it` | Conecta mi teclado y mi pantalla a esa terminal |
| `--rm` | Al salir con `exit`, el contenedor se borra solo |

El prompt cambió a `root@f3f287acbf38:/#`: usuario `root` (administrador), nombre de la máquina (el ID del contenedor), carpeta `/` y `#` porque soy root (un usuario común termina en `$`). Es lo mismo que pasa con `ssh`: **la terminal es mía, los comandos corren allá**.

`cat /etc/os-release` → **Ubuntu 26.04.1 LTS**. LTS = *Long Term Support*, 5 años de actualizaciones. Los servidores casi siempre usan una LTS.

## La misión: dejar un servidor listo para entrenar

Cada paso arranca con un problema real.

| # | Problema | Comando | Qué salió |
|---|---|---|---|
| 1 | ¿Dónde estoy y qué sistema es? | `whoami`, `pwd`, `cat /etc/os-release` | `root`, `/`, Ubuntu 26.04 |
| 2 | ¿Dónde pongo mis cosas? | `cd ~` | Mi home, `/root` |
| 3 | Mi script dice *Permission denied* | `ls -l` → `chmod +x` | `-rw-r--r--` → `-rwxr-xr-x` |
| 4 | Me falta un programa | `apt update` → `apt install -y htop` | `htop` instalado |
| 5 | ¿Me entra el modelo? | `df -h` | 428 GB libres |
| 6 | El disco se llenó: ¿qué lo ocupa? | `du -sh /usr /var /root` | `/usr` era la más pesada (los programas instalados) |
| 7 | Bajar algo de internet directo al servidor | `curl -L -O URL` | `config.json` de `all-MiniLM-L6-v2` (612 bytes) |
| 8 | Un proceso se colgó y quiero frenarlo | `ps aux \| grep sleep` → `kill PID` | `Terminated` |

## Paso por paso

### 1. El mapa de carpetas

En Linux todo cuelga de una sola raíz, `/`. Las 5 carpetas que se usan en el trabajo:

| Carpeta | Qué hay | Metáfora |
|---|---|---|
| `/home/usuario` (`~`) | Mis cosas: repos, entrenamientos | Mi escritorio |
| `/tmp` | Temporales, se borran al reiniciar | Bandeja de salida |
| `/etc` | Configuración del sistema | Tablero de la casa |
| `/var/log` | Logs del sistema | Caja negra del avión |
| `/usr/bin` | Programas instalados | Caja de herramientas |

`which ls` → `/usr/bin/ls`. Y `ls -l / | grep bin` mostró `bin -> usr/bin`: `bin` es un **enlace** (acceso directo) a `usr/bin`. La primera letra `l` = *link*.

**Mi home:** mi carpeta personal. En la Mac es `/Users/matiasmendez`; en un servidor, `/home/matias`; en el contenedor, como root, `/root`. `~` (Option + ñ) o `cd` solo me llevan ahí. **Nunca se trabaja en `/`**: ahí está el sistema.

### 2. Permisos

```
-  rwx  r-x  r-x
│   │    │    └── el resto de los usuarios
│   │    └─────── el grupo
│   └──────────── el dueño
└──────────────── tipo: - archivo, d carpeta, l enlace
```

`r` = leer, `w` = modificar, `x` = ejecutar, `-` = **ese permiso falta**.

```
echo 'echo hola desde linux' > saludo.sh
ls -l saludo.sh
```

- `echo 'texto' > archivo` crea un archivo con ese texto adentro, sin abrir un editor.
- Salió `-rw-r--r-- 1 root root 22 ... saludo.sh`: **nadie puede ejecutarlo**. Linux crea todos los archivos nuevos sin `x`, por seguridad. 22 bytes = 21 letras + el salto de línea.

`./saludo.sh` → *Permission denied*. El arreglo:

```
chmod +x saludo.sh
```

Quedó `-rwxr-xr-x` (la `x` en los tres grupos) y `./saludo.sh` imprimió `hola desde linux`. `ls` lo pinta de **verde**: verde = ejecutable.

- `chmod +x` → ejecución para todos. `chmod u+x` → solo para el dueño.
- `chmod 755` es lo mismo en números: `rwxr-xr-x`.

### 3. apt y sudo

`apt` es el **Homebrew de Ubuntu**. `sudo` = "ejecutá este comando como administrador". En un servidor real soy un usuario común y lo necesito; en el contenedor ya era root y no hacía falta.

```
apt update
apt install -y htop
```

- `apt update` **no instala nada**: baja el catálogo actualizado. En una máquina nueva viene vacío. Siempre primero.
- `-y` responde "sí" solo a "¿Querés continuar?".

`htop` en el contenedor mostró **solo 2 procesos**: `bash` (PID 1, lo primero que arrancó el contenedor) y `htop`. El contenedor solo ve sus procesos; los núcleos y la RAM son los de la máquina de Docker.

### 4. Espacio en disco

| Comando | Responde |
|---|---|
| `df -h` | ¿Cuánto **libre** le queda al disco? (columna `Avail`) |
| `du -sh carpeta` | ¿Cuánto **pesa** esta carpeta? |

`-h` = *human*: `7.5G` en lugar de un número enorme. En un servidor de IA, los culpables de siempre son `~/.cache` (modelos de Hugging Face) y `checkpoints/`.

### 5. Bajar algo de internet

```
apt install -y curl
curl -L -O https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2/resolve/main/config.json
```

| Parte | Qué hace |
|---|---|
| `curl URL` | Pide la dirección; sin nada más, imprime lo que recibe |
| `-O` | Lo guarda en un archivo con el nombre de la URL |
| `-L` | Sigue la redirección ("esto está en otra dirección") |

La salida mostró dos líneas: 280 bytes (el aviso de redirección) y 612 bytes (el archivo de verdad). `config.json` es el **manual** del modelo, no el modelo: dice cómo está armado (`vocab_size: 30522` tokens, `hidden_size: 384` = vector de 384 números).

`wget URL` hace lo mismo. `scp` y `rsync` mueven archivos entre mi Mac y el servidor (los leí; hace falta una segunda máquina).

### 6. Frenar un proceso colgado

Es el **Forzar salida** de la Mac, por terminal.

| Término | Qué es |
|---|---|
| Proceso | Un programa corriendo ahora |
| PID | Su número, como un DNI |
| `sleep 1000 &` | Programa de práctica que no hace nada 1000 segundos; `&` lo corre de fondo |

```
ps aux | grep sleep
kill 1857
```

1. `kill` necesita el PID, pero en la vida real no lo sé.
2. `ps aux` lista **todos** los procesos con su PID.
3. `| grep sleep` filtra la lista (como buscar un contacto en el celular).
4. La segunda línea que aparece es el propio `grep`: se ignora.
5. `kill 1857` → `Terminated`. Si no responde: `kill -9 1857`.

## Ejercicios (guiados)

**1.** Carpeta `ejercicio` en el home, tres archivos vacíos y listarlos con detalle:

```
cd
mkdir ejercicio
cd ejercicio
touch a.txt b.txt c.txt
ls -la
```

- `touch` crea archivos **vacíos**; acepta varios nombres separados por espacios.
- `-la` = `-l` (detalle) + `-a` (ocultos), juntos detrás de un guion.
- Salida: los tres de **0 bytes**, dueño `root`. Además `.` (esta carpeta) y `..` (la de arriba), las dos de **4096**: lo que ocupa la carpeta en sí (su índice), no su contenido. `..` tenía `drwx------`: solo el dueño entra a su home.

**2.** El compañero cuyo script dice *Permission denied*:

```
echo 'echo entrenando...' > entrenar.sh
./entrenar.sh
ls -l entrenar.sh
chmod +x entrenar.sh
./entrenar.sh
```

Reproduje el error, diagnostiqué con `ls -l` (faltaba la `x`), arreglé con `chmod +x` → `entrenando...`.

## Errores que cometí

| Escribí | Pasó | Era |
|---|---|---|
| `/saludo.sh` | *No such file or directory*: lo buscó en la raíz | `./saludo.sh` (esta carpeta) |
| `ls -1` (uno) | Solo los nombres | `ls -l` (ele) |
| `./.entrenar.sh` | Busca un archivo oculto que no existe | `./entrenar.sh` |
| `du -sh carpeta` | `carpeta` era un ejemplo, no una carpeta real | `du -sh /usr` |

## Mis dudas

- **¿Qué es mi home y por qué me muevo ahí?** Es mi carpeta personal; `/` es la del sistema. Lo primero en un servidor: `cd ~` y ahí clono.
- **¿Por qué el archivo nació sin `x`?** Por seguridad: ningún archivo se vuelve programa sin que yo lo decida.
- **¿Por qué `ls` pintó de verde?** Verde = ejecutable.
- **¿Qué bajé con `curl`?** El manual del modelo, no el modelo.
- **¿Por qué `ps aux | grep`?** Para encontrar el PID que necesita `kill`, sin leer cientos de líneas.

## Problema → comando (para el trabajo)

| Problema | Comando |
|---|---|
| ¿Dónde estoy? ¿Quién soy? ¿Qué sistema? | `pwd`, `whoami`, `cat /etc/os-release` |
| Ir a mi carpeta | `cd ~` o `cd` |
| *Permission denied* | `ls -l` → `chmod +x archivo` |
| Me falta un programa | `sudo apt update` → `sudo apt install -y programa` |
| ¿Tengo espacio? | `df -h` |
| ¿Qué ocupa el disco? | `du -sh carpeta` |
| Bajar algo de internet | `curl -L -O URL` o `wget URL` |
| Mover archivos Mac ↔ servidor | `scp` (chico) / `rsync -avz` (grande) |
| ¿Qué está corriendo? | `htop` o `ps aux \| grep nombre` |
| Frenar un proceso | `kill PID` → `kill -9 PID` |
| Crear archivo vacío / con texto | `touch archivo` / `echo 'texto' > archivo` |

## Diferencias Mac → Linux que me pueden hacer tropezar

| Mac | Linux |
|---|---|
| `brew install` | `sudo apt install` |
| `~/.zshrc` (zsh) | `~/.bashrc` (bash) |
| `Model.py` = `model.py` | Son **dos archivos distintos** |
| `open archivo` | No hay ventanas: `cat` o `less` |