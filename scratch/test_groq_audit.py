import os
import sys
from dotenv import load_dotenv
load_dotenv()

# Add project root to path
sys.path.append(os.getcwd())

from backend.services.auditor import PaperAuditor

def test_full_groq_audit():
    print("Inicializando PaperAuditor con Groq (llama-3.1-8b-instant)...")
    auditor = PaperAuditor(model_name="groq:llama-3.1-8b-instant")
    
    # Leer el archivo de texto de prueba
    test_file_path = "texto mal.txt"
    if not os.path.exists(test_file_path):
        print(f"Error: {test_file_path} no encontrado.")
        return
        
    with open(test_file_path, "r", encoding="utf-8") as f:
        text = f.read()
        
    print(f"Texto leído con éxito ({len(text)} caracteres). Iniciando auditoría...")
    
    # Ejecutar la auditoría en modo NeurIPS por defecto
    try:
        resultado = auditor.audit(
            text,
            status_callback=lambda msg, phase=None: print(f"  [Callback] {msg}"),
            criteria_mode="neurips"
        )
        print("\n--- RESULTADO DE LA AUDITORÍA CON GROQ ---")
        if "error" in resultado:
            print(f"Error detectado: {resultado['error']}")
        else:
            print(f"Claves del resultado: {list(resultado.keys())}")
            print(f"Reclamaciones (Claims) encontradas: {len(resultado.get('claims', []))}")
            print(f"Limitaciones (Limitations) encontradas: {len(resultado.get('limitations', []))}")
            print(f"Puntuación final: {resultado.get('score', {}).get('total_score', 'N/A')}")
    except Exception as e:
        print(f"Error durante la auditoría: {e}")

if __name__ == "__main__":
    test_full_groq_audit()
