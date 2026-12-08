# 00.04 · APIs y claves

Mi primera llamada a un modelo de lenguaje (Claude) desde Python, hecha de dos formas: con el SDK oficial de Anthropic y "a mano", con HTTP crudo. También aprendí a guardar la clave de API sin que se filtre, y rompí la llamada a propósito para leer el error.

## Qué construí

| Archivo | Qué hace |
|---|---|
| `first_api_call.py` | Llama a Claude con el **SDK** (`anthropic`) e imprime la respuesta, los tokens usados y el `stop_reason`. |
| `raw_http_call.py` | Hace **la misma llamada sin SDK**, armando el pedido HTTP a mano con `urllib`, e imprime el JSON completo que devuelve el servidor. |

## Resultados

- `first_api_call.py`: **24 tokens de entrada**, entre 83 y 96 de salida, `stop_reason: end_turn`.
- `raw_http_call.py`: el mismo pedido da los mismos tokens de entrada (una vez corregido el error del prompt, ver "Errores").
- Con una clave falsa: `HTTP Error 401: Unauthorized`. El servidor rechaza el pedido sin mirarlo y no cobra nada.

## Cómo correrlo

```bash
# desde la raíz del repo, con el entorno virtual activo
python phases/00-setup/04-apis-and-keys/first_api_call.py
python phases/00-setup/04-apis-and-keys/raw_http_call.py
```

Hace falta un archivo `.env` en la raíz del repo con tu clave (ver el paso a paso).

---

## Paso a paso para usar la API de forma segura

1. **Crear una clave solo para este proyecto** en la Consola de Anthropic (API Keys → Create Key). La Consola la muestra **una sola vez**. Una clave por proyecto: si se filtra, borrás solo esa y podés ver cuánto gasta cada una.
   - El saldo es de la **organización**, no de la clave: todas las claves de la organización descuentan del mismo saldo.
2. **Comprobar que git va a ignorar el `.env` *antes* de crearlo:**
   ```bash
   git check-ignore -v .env
   # .gitignore:18:.env    .env   → está ignorado (regla en la línea 18)
   ```
   Si no muestra nada, hay que agregar `.env` al `.gitignore` antes de seguir.
3. **Crear el `.env`** en la raíz del repo, con el editor (nunca con `echo` ni `export` en la terminal, porque la terminal guarda el historial de lo que escribís):
   ```
   ANTHROPIC_API_KEY=sk-ant-...
   ```
   Sin espacios alrededor del `=`, sin comillas, y con ese nombre exacto (es el que busca el SDK).
4. **Verificar con `git status`** que el `.env` no aparece en ninguna lista.
5. **Instalar las librerías** en el entorno virtual:
   ```bash
   uv pip install anthropic python-dotenv
   ```
   - `anthropic`: el SDK oficial.
   - `python-dotenv`: lee el `.env` y carga la clave en las variables de entorno. Sin él, Python no se entera de que el `.env` existe.

---

## El código, línea por línea

### `first_api_call.py` (con SDK)

```python
from dotenv import load_dotenv   # función que lee el archivo .env
import anthropic                 # SDK oficial de Anthropic

load_dotenv()                    # busca el .env (subiendo carpetas) y carga la clave en el entorno

client = anthropic.Anthropic()   # crea el cliente; toma la clave sola de ANTHROPIC_API_KEY

response = client.messages.create(
    model="claude-haiku-5-5",    # qué modelo responde (Haiku: el más chico y barato)
    max_tokens=256,              # tope de tokens de la respuesta
    messages=[                   # la conversación: lista de mensajes con role y content
        {"role": "user", "content": "¿Qué es una red neuronal? Respondé en una oración."}
    ],
)

print(response.content[0].text)  # content es una lista de bloques; el primero trae el texto
print("Tokens:", response.usage.input_tokens, "de entrada,", response.usage.output_tokens, "de salida")
print("stop_reason:", response.stop_reason)  # por qué dejó de escribir
```

Por qué es necesaria cada parte:
- **La clave no aparece en el código.** `load_dotenv()` la pasa del `.env` al entorno, y `anthropic.Anthropic()` la busca ahí. Por eso este archivo se puede subir a GitHub sin problema.
- **`messages` es una lista** porque es la conversación entera. Un chatbot "recuerda" porque en cada pedido se le reenvían todos los mensajes anteriores, alternando `user` y `assistant`.
- **`content` también es una lista** de bloques, cada uno con un `type`. Hoy vino uno de tipo `text`, pero con agentes van a venir bloques `tool_use` mezclados con texto.

### `raw_http_call.py` (HTTP a mano)

```python
import os                    # para leer variables de entorno
import json                  # convierte entre diccionarios de Python y texto JSON
import urllib.request        # viene con Python: manda pedidos HTTP
from dotenv import load_dotenv

load_dotenv()                # carga ANTHROPIC_API_KEY del .env en el entorno

# Endpoint: la dirección del servicio de mensajes
url = "https://api.anthropic.com/v1/messages"

# Headers: lo que va escrito "en el sobre"
headers = {
    "Content-Type": "application/json",            # aviso: adentro va JSON
    "x-api-key": os.environ["ANTHROPIC_API_KEY"],  # la clave: quién soy y quién paga
    "anthropic-version": "2023-06-01",             # versión del formato de la API
}

# Body: el pedido, de diccionario a texto JSON y de texto a bytes
body = json.dumps({
    "model": "claude-haiku-5-5",
    "max_tokens": 256,
    "messages": [
        {"role": "user", "content": "¿Qué es una red neuronal? Respondé en una oración."}
    ],
}).encode()                  # texto -> bytes (por la red viajan bytes)

# Arma el pedido completo, pero todavía no lo manda
req = urllib.request.Request(url, data=body, headers=headers, method="POST")

# Lo manda, espera la respuesta y cierra la conexión al terminar el bloque
with urllib.request.urlopen(req) as resp:
    result = json.loads(resp.read())   # bytes JSON -> diccionario de Python

# Muestra el JSON completo, indentado y con tildes legibles
print(json.dumps(result, indent=2, ensure_ascii=False))
```

Por qué es necesaria cada parte:
- **`os.environ["ANTHROPIC_API_KEY"]`**: si la clave no existe, falla enseguida con `KeyError`, en lugar de mandar un pedido sin clave.
- **`anthropic-version`**: fija el formato de la API que habla mi código, para que no se rompa si Anthropic lo cambia.
- **`json.dumps(...)` + `.encode()`**: son dos conversiones, de diccionario a texto JSON y de texto a bytes.
- **`Request(...)`** solo arma el pedido. **`urlopen`** es lo que lo manda. `POST` significa "te mando datos" (GET sería "dame algo", lo que hace el navegador).
- **`with`**: cierra la conexión al terminar, aunque haya un error.
- **`.read()` + `json.loads`**: es el camino inverso, de bytes a diccionario.

---

## SDK contra HTTP a mano: hacen exactamente lo mismo

Los dos archivos hacen la llamada completa, cada uno por su cuenta. Lo único que cambia es **quién arma el sobre**: la librería o yo.

| Tarea | SDK (`first_api_call.py`) | A mano (`raw_http_call.py`) |
|---|---|---|
| Cargar la clave del `.env` | `load_dotenv()` | `load_dotenv()` |
| Poner la clave en el sobre | automático en `anthropic.Anthropic()` | `"x-api-key": os.environ[...]` en `headers` |
| Saber la dirección | la librería ya la conoce | `url = "https://api.anthropic.com/v1/messages"` |
| Armar el pedido | `messages.create(model=..., max_tokens=..., messages=...)` | el mismo contenido, convertido con `json.dumps(...).encode()` |
| Mandarlo y esperar | dentro de `messages.create` | `Request(...)` + `urlopen(req)` |
| Leer la respuesta | objeto: `response.usage.input_tokens` | diccionario: `result["usage"]["input_tokens"]` |

**El SDK convierte las claves del diccionario JSON en atributos con punto.** Esa es buena parte de lo que hace.

**¿Para qué hacerlo a mano si en el trabajo real se usa el SDK?**
1. **Para entender qué pasa por debajo**, y que el SDK deje de ser magia.
2. **Para depurar.** Los errores hablan en el idioma del sobre (status codes, headers, campos JSON).
3. **No todo tiene SDK.** Con HTTP crudo se puede hablar con cualquier API: el patrón siempre es endpoint + clave + JSON de ida y de vuelta.
4. **Lo que viene habla este idioma.** MCP (Fase 13) también son mensajes JSON que van y vienen. Y es una pregunta típica de entrevista.

---

## La respuesta JSON

```json
{
  "model": "claude-haiku-5-5",
  "id": "msg_...",
  "role": "assistant",
  "content": [{ "type": "text", "text": "Una red neuronal es..." }],
  "stop_reason": "end_turn",
  "usage": { "input_tokens": 24, "output_tokens": 93, "...": "..." }
}
```

- `content`: lista de bloques con `type` (por eso `content[0].text`).
- `role: assistant`: la respuesta del modelo. Yo mando `user`.
- `usage`: los tokens que se cobran, contados por separado los de entrada y los de salida.
- `id`: número de seguimiento del pedido. `model`: qué modelo respondió.
- Los campos `cache_*` (caché de prompts, Fase 11) y `thinking_tokens` (modelos que razonan antes de responder) quedan para más adelante.

### `stop_reason`: por qué el modelo dejó de escribir

| Valor | Qué pasó | ¿Respuesta completa? |
|---|---|---|
| `end_turn` | Terminó por su cuenta | Sí |
| `max_tokens` | Llegó al tope de `max_tokens` | **No**, cortada en el medio |
| `stop_sequence` | Encontró un texto marcado como señal de "pará acá" | Sí, a propósito |
| `tool_use` | Quiere usar una herramienta y espera a que mi código la ejecute | Falta mi parte (agentes, Fases 13–14) |

Un programa revisa este campo antes de confiar en la respuesta.

---

## Romperlo a propósito: el 401

```bash
ANTHROPIC_API_KEY=sk-ant-esto-es-falso python phases/00-setup/04-apis-and-keys/raw_http_call.py
# urllib.error.HTTPError: HTTP Error 401: Unauthorized
```

- **401 = "no sé quién sos".** El servidor revisa la clave antes que nada: si es falsa, rechaza sin mirar el contenido y no cobra. (Un JSON mal armado daría **400 Bad Request**).
- Explotó en el `urlopen`: nunca llegó al `json.loads` ni al `print`.
- **Cómo leer un traceback:** la última línea dice *qué* pasó, y la última línea que es de *mi* archivo dice *dónde*. Lo del medio es código interno de las librerías.

### Por qué gana la clave falsa y no la del `.env`

```
1. La terminal arranca Python con ANTHROPIC_API_KEY=falsa ya puesta
2. load_dotenv() lee el .env, ve que la variable ya existe → no la toca
3. os.environ["ANTHROPIC_API_KEY"] → devuelve la falsa
```

`load_dotenv()` **no pisa** variables que ya existen, y eso es a propósito. En mi Mac la clave sale del `.env`. En un servidor de producción no hay `.env`: la clave se configura como variable de entorno. Gracias a esa regla, **el mismo código funciona en los dos lugares sin cambiar una línea**. (`load_dotenv(override=True)` invierte la regla).

---

## Conceptos clave

- **API:** una forma de pedirle algo a un programa que corre en otra computadora.
- **Endpoint:** la dirección (URL) de un servicio de la API.
- **HTTP:** las reglas para hacer pedidos por la red. Un pedido tiene **headers** (el sobre) y **body** (el contenido).
- **POST / GET:** "te mando datos" / "dame algo".
- **JSON:** formato estándar para escribir datos como texto. Se parece a un diccionario de Python.
- **Clave de API:** texto al azar que identifica la cuenta y quién paga. El servidor la busca en su base de datos y no vence hasta que la borrás. (Un **JWT**, en cambio, lleva la información adentro, firmada, y suele vencer).
- **Token (de texto):** un pedazo de texto, más o menos una palabra o parte de una. Es la unidad de cobro. En inglés son unos 4 caracteres; el español usa más tokens para el mismo texto. La salida cuesta unas 5 veces más que la entrada, porque se genera de a un token, en serie, mientras que la entrada se procesa en paralelo.
- **SDK:** librería oficial que arma y manda el pedido por vos.
- **Variable de entorno:** un valor que el sistema le pasa al programa al arrancar (`os.environ`).
- **Ignored vs untracked:** un archivo *untracked* aparece en `git status` y `git add .` lo agregaría. Uno *ignored* coincide con el `.gitignore`, no aparece y `git add .` lo saltea. El `.env` tiene que ser *ignored*.

## Lo que aprendí

- La clave nunca va en el código ni en la terminal: va en un `.env` ignorado por git, y eso se comprueba **antes** de crearlo.
- El SDK y el HTTP crudo son el mismo pedido; el SDK solo me ahorra trabajo.
- Cada cambio mínimo en el texto cambia los tokens, y por lo tanto el costo.
- Leer `stop_reason` para saber si una respuesta está completa.
- Leer un traceback empezando por la última línea.

## Errores que tuve

- **`No such file or directory` (dos veces):** corría el script desde `~/ai-engineering` (la terminal de VS Code arranca en el workspace) en vez de la raíz del repo. Solución: `cd ai-engineering-journey`. Hábito: mirar la última palabra del prompt antes de correr algo.
- **24 contra 30 tokens de entrada con "la misma" pregunta:** había una diferencia mínima en el texto del prompt de uno de los dos archivos. Como la diferencia era constante, tenía que ser algo fijo del pedido. Lo encontré comparando las líneas con `grep` en lugar de mirar a ojo.
- **Confundí *untracked* con *ignored*** al explicar por qué el `.env` no aparecía en `git status`.

## Comandos útiles

```bash
git check-ignore -v .env                 # ¿git ignora este archivo? ¿por qué regla?
git status --ignored                     # muestra también los archivos ignorados
uv pip install anthropic python-dotenv   # instalar las librerías
python -c "import anthropic, dotenv; print(anthropic.__version__)"   # comprobar la instalación
grep -n "content\|model" phases/00-setup/04-apis-and-keys/*.py      # comparar líneas entre archivos
VARIABLE=valor python script.py          # variable de entorno solo para esa ejecución
```