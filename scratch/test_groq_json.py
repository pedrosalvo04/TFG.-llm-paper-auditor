import os
from dotenv import load_dotenv
load_dotenv()

from groq import Groq

api_key = os.getenv("GROQ_API_KEY")
client = Groq(api_key=api_key)

try:
    completion = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {
                "role": "system",
                "content": "You are a helpful assistant. You must output only valid JSON."
            },
            {
                "role": "user",
                "content": "Give me a JSON object with two fields: 'name' (value: 'Groq') and 'speed' (value: 'ultra fast')."
            }
        ],
        response_format={"type": "json_object"}
    )
    print("--- RESPUESTA JSON DE GROQ ---")
    print(completion.choices[0].message.content)
except Exception as e:
    print(f"Error testing JSON mode: {e}")
