import os                    # módulo para hablar con el sistema operativo (acá: leer variables de entorno)
import json                  # convierte entre diccionarios de Python y texto JSON
import urllib.request        # viene con Python: sirve para mandar pedidos HTTP
from dotenv import load_dotenv  # función que lee el archivo .env

load_dotenv()                # carga ANTHROPIC_API_KEY del .env en las variables de entorno

# Endpoint: la dirección del servicio de mensajes de Anthropic
url = "https://api.anthropic.com/v1/messages"

# Headers: lo que va escrito "en el sobre"
headers = {
    "Content-Type": "application/json",            # aviso: adentro va JSON
    "x-api-key": os.environ["ANTHROPIC_API_KEY"],  # tu clave (identifica quién paga)
    "anthropic-version": "2023-06-01",             # versión del formato de la API
}

# Body: el pedido en sí, de diccionario a texto JSON y de texto a bytes
body = json.dumps({
    "model": "claude-haiku-5-5",   # qué modelo responde
    "max_tokens": 256,             # tope de tokens de la respuesta
    "messages": [                  # la conversación (hoy, un solo mensaje)
        {"role": "user", "content": "¿Qué es una red neuronal? Respondé en una oración."}
    ],
}).encode()                        # .encode(): texto -> bytes (lo que viaja por la red)

# Arma el pedido completo: dirección + contenido + sobre + tipo de pedido
req = urllib.request.Request(url, data=body, headers=headers, method="POST")

# Lo manda, espera la respuesta y cierra la conexión al terminar el bloque
with urllib.request.urlopen(req) as resp:
    result = json.loads(resp.read())   # .read(): bytes recibidos; json.loads: JSON -> diccionario

# Muestra el diccionario como JSON legible (indentado y con tildes)
print(json.dumps(result, indent=2, ensure_ascii=False))