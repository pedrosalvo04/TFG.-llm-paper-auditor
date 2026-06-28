import os
from dotenv import load_dotenv
load_dotenv()

from groq import Groq

# Leer la api key del .env (que ya actualizamos)
api_key = os.getenv("GROQ_API_KEY")
print(f"API Key detectada: {api_key[:10]}...")

client = Groq(api_key=api_key)
completion = client.chat.completions.create(
    model="llama-3.1-8b-instant",
    messages=[
        {
            "role": "user",
            "content": "Explain why fast inference is critical for reasoning models"
        }
    ]
)
print("--- RESPUESTA DE GROQ ---")
print(completion.choices[0].message.content)
