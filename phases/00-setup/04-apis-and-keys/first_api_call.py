from dotenv import load_dotenv
import anthropic

load_dotenv()  # busca el .env (subiendo carpetas) y carga las variables de entorno en el sistema operativo

client = anthropic.Anthropic() # toma la clave sola de ANTHROPIC_API_KEY

response = client.messages.create(
    model="claude-haiku-5-5",
    max_tokens=256,
    messages=[
        {
            "role": "user",
            "content": "¿Qué es una red neuronal? Respondé en una oración."
        }
    ],


)
print(response.content[0].text)
print("Tokens:", response.usage.input_tokens, "de entrada,", response.usage.output_tokens, "de salida")
print("stop_reason:", response.stop_reason)