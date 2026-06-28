import os
from dotenv import load_dotenv
load_dotenv()

from groq import Groq

api_key = os.getenv("GROQ_API_KEY")
client = Groq(api_key=api_key)

try:
    models = client.models.list()
    print("--- AVAILABLE GROQ MODELS ---")
    for model in models.data:
        print(f"ID: {model.id} | Owned by: {model.owned_by}")
except Exception as e:
    print(f"Error: {e}")
