# 00.09 · Data Management

Cómo conseguir datos, guardarlos, dividirlos y cuidar que no terminen en git. Todo proyecto de IA empieza por los datos: si los dividís mal o no podés repetir la división, los resultados no valen.

## Conceptos clave

| Concepto | Qué es | Por qué importa |
|---|---|---|
| **Hugging Face Hub** | El "GitHub de los datasets y modelos". Se nombran `dueño/nombre`. | Antes de juntar datos propios, buscás si alguien ya publicó algo parecido. |
| **Caché** (`~/.cache/huggingface/`) | Copia en el **disco** de lo que ya bajaste (`datasets/` para datasets, `hub/` para modelos). | La segunda vez no se vuelve a bajar. Como las imágenes de Docker. |
| **Split** | Cada pila en que se divide el dataset: train, validation y test. | El modelo aprende con unas y se evalúa con otras. |
| **Seed** | Número que fija cómo se mezcla al azar. | Misma seed → misma división, en cualquier máquina (**reproducibilidad**). |
| **CSV / JSON** | Texto, fila por fila. | Para que lo lea una persona o para pasarlo a otro sistema. |
| **Parquet** | Binario, **columna por columna** y comprimido. | El formato para **guardar** datasets de IA. |
| **Arrow** | Como Parquet, pero en memoria. | Lo que usa `datasets` por dentro. |
| **Streaming** | Traer las filas de a una, sin bajar todo. | Para datasets que no entran en el disco. Como Netflix contra bajar la película. |
| **Fingerprint** | Hash de los datos. | Comprueba que dos personas usan **exactamente** los mismos datos. |
| **Benchmark** | Dataset con un test estándar que usa todo el mundo. | Permite comparar tu resultado con el de otros. |

## Los tres splits (como estudiar para un examen)

| Split | Examen | Para qué | Típico |
|---|---|---|---|
| **Train** | Ejercicios de la guía | El modelo aprende con estos datos | 80% |
| **Validation** | Simulacros | Ver cómo va mientras entrena y ajustar | 10% |
| **Test** | Examen final | La nota real, una sola vez, al final | 10% |

**Regla de oro:** el modelo nunca ve el test mientras aprende. Si lo ve, es como tener el examen de antemano: la nota sale alta pero no vale nada.

## Lo que hice, paso a paso

### 1. Instalar las librerías

```
uv pip install datasets huggingface_hub
```

Por qué: `datasets` baja y maneja datasets; `huggingface_hub` baja modelos y archivos. Se instalaron en la caja del curso, con 10 paquetes en total (dependencias transitivas). Entre ellos, `pyarrow` (Arrow y Parquet) y `pandas` (tablas, se usa en la Fase 02).

### 2. Bajar un dataset y mirarlo (`cargar_datos.py`)

```python
ds = load_dataset("cornell-movie-review-data/rotten_tomatoes")
print(ds)
print(ds["train"][0])
for fila in ds["train"].select(range(3)):
    print(fila["label"], "→", fila["text"])
```

Qué salió:
- La primera vez bajó **3 archivos Parquet** (train, validation y test): el dataset ya venía dividido. La segunda vez no aparecieron las barras de descarga, porque salió de la **caché**.
- `print(ds)` no muestra las reseñas: muestra un **resumen**, como la etiqueta de una caja de mudanza.

```
train:       8530 filas   → 80%
validation:  1066 filas   → 10%
test:        1066 filas   → 10%
columnas: text (la reseña) y label (1 = positiva, 0 = negativa)
```

- `ds["train"][0]` = de la pila train, la fila 0. Python la muestra como diccionario `{columna: valor}`. Las `\'` son solo cómo Python escribe un apóstrofo.
- Todavía **no se entrenó nada**: son solo datos. El 80% está reservado para entrenar más adelante.

> **En el trabajo, esto es lo primero que hacés con cualquier dataset: mirar qué splits trae, cuántas filas, qué columnas y un ejemplo.** Y leer algunas filas a mano: la tercera reseña, "effective but too-tepid biopic" (efectiva pero demasiado tibia), tiene etiqueta 1 (positiva). **Las etiquetas las ponen personas y a veces son dudosas**, y el modelo aprende con sus errores incluidos.

**¿Por qué usar los splits que trae el dataset?** Porque todos los que usan `rotten_tomatoes` rinden el mismo test (benchmark), así que los resultados se pueden comparar. Si lo divido de nuevo, mi número no es comparable con el de nadie.

### 3. Comparar formatos (`formatos.py`)

Guardé las mismas 500 reseñas en los tres formatos, en la carpeta `datos/`:

```
muestra.csv          59,539 bytes
muestra.json         68,473 bytes
muestra.parquet      41,350 bytes
```

- **JSON es el más pesado** porque repite `"text"` y `"label"` en cada una de las 500 filas. CSV escribe los nombres una sola vez, en el encabezado.
- **Parquet salió solo 1,4× más chico que CSV**, porque casi todo es texto libre y el texto se comprime poco. La gran ventaja de Parquet aparece con muchas columnas de números y millones de filas. Además, puede leer **una sola columna** sin pasar por el resto.

### 4. Dividir yo mismo, con seed (`dividir.py`)

Como si el dataset no viniera dividido:

```
             8530 reseñas (pila train)
                  │
     1er corte: mezclar (seed 42) y separar el 20%
                  │
        ┌─────────┴─────────┐
   80% = 6824          20% = 1706
   → TRAIN                  │
              2do corte: partir al 50% (seed 42)
                            │
                   ┌────────┴────────┐
               853 → VAL          853 → TEST
```

- Salió `Train: 6824  Val: 853  Test: 853`. Son **filas** (reseñas), no columnas.
- Lo corrí dos veces y la primera reseña del test salió **igual** ("it is a testament of quiet endurance..."). Eso es la reproducibilidad.
- `train_test_split` siempre devuelve dos partes llamadas `"train"` y `"test"`, aunque en el 2do corte una la use como validation. Son solo nombres.
- **¿Por qué 42?** Cualquier número sirve: cada uno da una mezcla distinta, pero siempre la misma. El 42 es un chiste de *Guía del autoestopista galáctico*, que quedó como costumbre.
- **¿Por qué se mezcla otra vez en el 2do corte?** No hace falta: `train_test_split` siempre mezcla antes de cortar. No molesta, y con la seed sigue siendo reproducible.
- Error que tuve: escribí `dividir.py` sin `python` adelante → `command not found`.

### 5. Use It: el script del curso (`data_utils.py`)

```
python ~/ai-engineering/ai-engineering-from-scratch/phases/00-setup-and-tooling/09-data-management/code/data_utils.py
```

El script está en el repo del curso; lo que **baja** viene del Hub. Hace todo lo anterior en una sola corrida. Lo nuevo:
- `ClassLabel(names=['neg', 'pos'])`: el 0 significa *neg* y el 1 significa *pos*.
- **Streaming**: trajo 3 filas sin cargar todo.
- **Archivo de un modelo**: bajó el `config.json` de `sentence-transformers/all-MiniLM-L6-v2` a `~/.cache/huggingface/hub/.../snapshots/1110a243.../`. Ese hash es la versión, como un commit. Este modelo convierte textos en vectores: lo voy a usar para el RAG del proyecto estrella.
- **Fingerprint** `95b6a4c115c8ac8b`: hash de las primeras 100 filas.
- **Caché**: 20 archivos, 1,4 MB.

### 6. Archivos pesados fuera de git

Git no está hecho para archivos de GB (GitHub rechaza los de más de 100 MB).

| Opción | Cómo funciona | Cuándo |
|---|---|---|
| **`.gitignore`** | No se suben; se vuelven a generar o a bajar del Hub | **Lo que uso en el curso** |
| **Git LFS** | En git queda una "ficha" y el archivo vive en otro servidor | Equipos que comparten modelos propios |
| **DVC** | "Git para datos": versiona datasets en la nube (S3, Google Cloud) | Experimentos que hay que reproducir exactos entre máquinas |

Agregué al `.gitignore` de la raíz:

```
datos/
*.parquet
*.safetensors
*.pt
```

(`.safetensors` y `.pt` son formatos de pesos de modelos.) Comprobado:

```
git check-ignore -v datos/muestra.csv
.gitignore:20:datos/	datos/muestra.csv
```

## Comandos y funciones de la lección

| Para qué | Código |
|---|---|
| Instalar | `uv pip install datasets huggingface_hub` |
| Bajar un dataset | `load_dataset("dueño/nombre")` |
| Solo un split | `load_dataset(..., split="train")` |
| Sin bajar todo | `load_dataset(..., streaming=True)` |
| Una fila | `ds["train"][0]` |
| Las primeras N filas | `ds.select(range(N))` |
| Guardar | `.to_csv()`, `.to_json()`, `.to_parquet()` |
| Dividir | `ds.train_test_split(test_size=0.2, seed=42)` |
| Tamaño de un archivo | `os.path.getsize(ruta)` |
| Comprobar que git ignora algo | `git check-ignore -v <archivo>` |