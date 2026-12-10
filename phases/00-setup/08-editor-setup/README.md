# 00.08 · Editor Setup

Dejar VS Code configurado para trabajar en IA: que marque los errores antes de correr el código y que lo deje prolijo solo.

## Conceptos clave

| Concepto | Qué es | Por qué importa |
|---|---|---|
| **Language server** | Programa aparte que entiende el lenguaje. En Python es **Pylance**. | VS Code no sabe Python: le pregunta todo a Pylance (autocompletado, tipos, errores). |
| **LSP** | Language Server Protocol: el "idioma" estándar entre el editor y el language server. | Por eso Pylance anda igual en VS Code, Cursor o Neovim. |
| **Formatter** (Black) | Acomoda espacios, comillas y saltos de línea. **No cambia lo que hace el código.** | Todo el equipo escribe con el mismo estilo y en los diffs de git solo se ven los cambios reales. |
| **Linter** (Ruff) | Marca errores comunes: imports sin usar, variables sin definir. | Encuentra errores antes de correr el código. |
| **Remote SSH** | Extensión que instala un VS Code Server en otra máquina y deja la pantalla en tu Mac. | Para programar en una máquina con GPU alquilada como si fuera local. |

```
Vos escribís → VS Code → "¿qué es esto?" → Pylance
               VS Code ← "es un int; acá hay un error" ← Pylance
```

## Lo que hice, paso a paso

**1. Instalé las extensiones Black Formatter (Microsoft) y Ruff (Astral)** desde el panel de extensiones (`Cmd+Shift+X`).
Por qué: Python, Pylance, Jupyter y el debugger ya estaban desde la 00.04 (7 dic). Faltaban el formatter y el linter.

**2. Configuré el workspace** con `Cmd+Shift+P` → *Preferences: Open Workspace Settings (JSON)*. Lo agregué al lado de `chat.disableAIFeatures`, que ya estaba:

```jsonc
"[python]": {
    "editor.defaultFormatter": "ms-python.black-formatter",
    "editor.formatOnSave": true
},
"ruff.lint.run": "onSave",
"editor.rulers": [88, 120],
"files.autoSave": "afterDelay",
"notebook.output.scrolling": true
```

| Ajuste | Por qué |
|---|---|
| Black + `formatOnSave` | Al guardar, el código queda prolijo sin que tenga que pensar en eso. |
| `ruff.lint.run: onSave` | Ruff revisa el archivo cada vez que guardo. |
| `rulers` 88 y 120 | Rayitas verticales: Black corta las líneas a los 88 caracteres; la de 120 avisa si un comentario es demasiado largo. |
| `autoSave` | Me olvido de guardar y termino corriendo código viejo. Así se guarda solo. |
| `notebook.output.scrolling` | Un entrenamiento imprime miles de líneas: así la salida queda en una caja con scroll. |

⚠️ **El guardado automático no dispara a Black.** Black corre solo cuando guardo a mano con `Cmd+S`.

**3. Lo probé con `prueba_editor.py`**, un código desprolijo a propósito:

```python
import os
def sumar(a:int,b:int)->int:
    return a+b
resultado=sumar( 2,'3' )
print( resultado )
```

Qué salió (todo como se esperaba):
- **Pylance** subrayó `'3'`: le paso un texto a una función que espera un `int`. Lo marcó **antes de correr**.
- **Ruff** marcó `import os` como import sin usar.
- **Black**, con `Cmd+S`, acomodó los espacios y agregó las líneas en blanco.

El error de `'3'` lo dejé a propósito, como ejemplo.

## Remote SSH (lo vi leído, no tengo servidor)

| | `ssh` en la terminal | Remote SSH |
|---|---|---|
| Qué veo | Solo texto | VS Code completo: archivos, editor, terminal, debugger |
| Dónde corre Pylance | — | En el servidor, porque ahí están el código y las librerías |
| Cómo me conecto | `ssh usuario@ip` | `Cmd+Shift+P` → *Remote-SSH: Connect to Host* |

En el trabajo: abro la carpeta del proyecto que está en la máquina con GPU y programo igual que en la Mac. Con la terminal dividida (`Cmd+\`) dejo el entrenamiento en un lado y `nvidia-smi` en el otro.

## Otras ideas

- **`.vscode/extensions.json`**: si lo subo con un proyecto, VS Code le sugiere a quien lo abra que instale esas extensiones. Lo voy a usar en el proyecto estrella.
- **Cursor y Windsurf** son copias de VS Code con IA: la misma configuración funciona en los dos.
- **Neovim**: solo si ya lo usás. Aprenderlo ahora competiría con aprender IA.

## Atajos útiles

| Acción | Atajo |
|---|---|
| Paleta de comandos | `Cmd+Shift+P` |
| Extensiones | `Cmd+Shift+X` |
| Abrir/cerrar terminal | `` Ctrl+` `` |
| Dividir terminal | `Cmd+\` |