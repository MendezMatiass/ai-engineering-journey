# 00.05 Jupyter Notebooks

## Qué construí

- `primer_notebook.ipynb`: un notebook con un experimento de **estado oculto** (correr celdas fuera de orden), una medición con `%timeit` y una celda de texto en Markdown.
- Lo convertí a script con `nbconvert` para ver qué pasa con el Markdown y con los comandos mágicos (el `.py` no quedó en el repo, ver "Errores").

## Conceptos clave

**Las tres piezas de un notebook:**

| Pieza | Qué es | Qué hace | Analogía |
|---|---|---|---|
| **Notebook** (`.ipynb`) | Un archivo en el disco | Guarda el código de cada celda, las celdas de texto y las salidas de la última ejecución. No ejecuta nada. | La hoja del cuaderno |
| **Interfaz** (VS Code + extensión Jupyter) | El programa que muestra el notebook | Dibuja las celdas; al apretar ▶ le manda el código al kernel y pinta la respuesta | El escritorio |
| **Kernel** | Un proceso de Python que queda prendido | Ejecuta el código que le llega y guarda las variables en memoria | La calculadora prendida |

- **Proceso:** un programa que está corriendo en este momento.
- **Elegir el kernel = elegir qué Python ejecuta las celdas.** Uso el `.venv` del repo del curso, para tener numpy, torch, etc.
- **`[n]` al lado de cada celda:** el orden en que el kernel la ejecutó (su última ejecución). No tiene por qué coincidir con el orden en pantalla.
- **Estado oculto:** el resultado depende de un orden de ejecución que no se ve leyendo el código de arriba abajo. Ejemplo: `x = 10` → `y = x * 2` → `x = 100` → `print(y)` imprime 20, porque `y` no se recalcula sola. Si corro primero `x = 100` y después `y = x * 2`, imprime 200.
- **Lo que ves en pantalla no garantiza qué hay en memoria.** Restart vacía la memoria del kernel, pero las salidas viejas siguen a la vista (están guardadas en el archivo). Si reinicio la Mac, el archivo sigue igual y el kernel arranca vacío.
- **La prueba de la verdad: Restart + Run All.** Si el notebook corre así sin errores, no depende de ningún estado oculto.
- **Celda Markdown:** la resuelve la interfaz, no pasa por el kernel (por eso no tiene `[n]`).
- **Comandos mágicos (`%`):** no son Python, son extras del kernel (IPython). `%timeit` mide una línea (la repite muchas veces y promedia); `%%time` mide la celda entera una vez.
- **Leer `%timeit`:** `3.5 ms ± 151 μs per loop (mean ± std. dev. of 7 runs, 100 loops each)` = promedio 3,5 ms, variación de ~0,15 ms (desvío estándar), 7 tandas de 100 = 700 ejecuciones. μs = microsegundo = milésima de ms.
- **Multiplicar matrices n×n cuesta ~n³ operaciones:** si el lado se multiplica por 4, el trabajo crece 64 veces. Por eso 1000×1000 en CPU (3,5 ms) es mucho más rápida que 4000×4000 en GPU (~45 ms, lección 00.03).

**Qué hay adentro de un `.ipynb`:** es **JSON**.

| En la interfaz ves... | En el archivo está como... |
|---|---|
| El código de la celda | `"source"` |
| El número entre corchetes | `"execution_count"` |
| La salida (la "foto") | `"outputs"` |
| Código o texto | `"cell_type"`: `"code"` o `"markdown"` |

**Notebook vs. script: "explorar en notebook, entregar en script".**

| | Notebook | Script `.py` |
|---|---|---|
| Para qué | Explorar: probar ideas, mirar datos, graficar | Entregar: código que otro corre o que va a producción |
| Ventaja | Variables vivas, resultados al toque | Corre siempre igual, de arriba abajo, sin estado oculto |
| En git | Difícil de revisar (JSON con salidas) | Diferencias claras, línea por línea |

**`nbconvert` (notebook → script):**
- Lee el **archivo del disco**, no la pantalla ni el kernel: hay que guardar (Cmd+S) antes de convertir.
- Las celdas Markdown pasan a comentarios `#`; `[n]` pasa a `# In[n]:`.
- `%timeit a @ a` pasa a `get_ipython().run_line_magic('timeit', 'a @ a')`. `get_ipython()` solo existe dentro de un kernel de Jupyter: corriendo el `.py` con `python` imprime `20` y después da `NameError`. **Lo convertido es un punto de partida: hay que limpiarlo.**

## Cómo lo armé

1. Crear la carpeta de la lección (desde `ai-engineering-journey`): `mkdir -p phases/00-setup/05-jupyter-notebooks`
2. En VS Code: clic derecho en la carpeta → New File → `primer_notebook.ipynb`.
3. **Select Kernel** (arriba a la derecha) → Python Environments → el `.venv` de `ai-engineering-from-scratch` (Python 3.12).
4. Ejecutar celdas con **Shift+Enter**; **Restart** y **Run All** en la barra de arriba.

## Comandos útiles

```bash
head -30 archivo.ipynb
jupyter nbconvert --to script archivo.ipynb
rmdir -- carpeta_vacia_1 carpeta_vacia_2
```

- `head -30`: muestra las primeras 30 líneas de un archivo.
- `nbconvert --to script`: crea un `.py` al lado del notebook, sin tocar el original.
- `rmdir`: borra solo carpetas **vacías** (más seguro que `rm -r`). `--` = "de acá en adelante todo son nombres, no opciones".

## Errores que tuve

- **Comentarios en la terminal:** en zsh (la terminal de la Mac), `#` **no** es comentario cuando escribo o pego comandos. `mkdir -p carpeta # -p crea...` creó carpetas vacías llamadas `#`, `-p`, `crea`, `las`, etc. Las borré con `rmdir -- '#' -p crea ...`. Regla: nada de comentarios en la misma línea de un comando.
- **`nbconvert` sin guardar:** el `.py` salió sin mis celdas nuevas porque el notebook tenía cambios sin guardar (el punto ● en la pestaña).
- **El `.py` convertido no corre solo:** `NameError: name 'get_ipython' is not defined`. No lo subí al repo porque era un script roto; el experimento queda contado acá.