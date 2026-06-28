import sys
import os
from unittest.mock import MagicMock, patch

# Mocking streamlit
sys.modules['streamlit'] = MagicMock()

# Add project root to path
sys.path.append(os.getcwd())

from backend.common.llm_client import LLMClient

def test_groq_initialization():
    # Establecer la API key ficticia para evitar advertencias
    with patch.dict(os.environ, {"GROQ_API_KEY": "gsk_testkey"}):
        client = LLMClient(model_name="groq:llama-3.1-8b-instant")
        assert client.provider == "groq"
        assert client.model_name == "llama-3.1-8b-instant"
        print("OK: Groq initialization test passed!")

def test_groq_generate_success():
    with patch.dict(os.environ, {"GROQ_API_KEY": "gsk_testkey"}):
        client = LLMClient(model_name="groq:llama-3.1-8b-instant")
        
        # Mock completions.create
        mock_completion = MagicMock()
        mock_choice = MagicMock()
        mock_choice.message.content = '{"status": "success", "result": "mocked"}'
        mock_completion.choices = [mock_choice]
        
        with patch.object(client.groq_client.chat.completions, 'create', return_value=mock_completion) as mock_create:
            print("Testing Groq successful generation...")
            response = client.generate("test prompt")
            print(f"Result: {response.text}")
            assert response.text == '{"status": "success", "result": "mocked"}'
            assert mock_create.call_count == 1
            print("OK: Groq success logic test passed!")

def test_groq_generate_missing_key():
    # Forzar GROQ_API_KEY a vacio
    with patch.dict(os.environ, {}, clear=True):
        client = LLMClient(model_name="groq:llama-3.1-8b-instant")
        # Aseguramos que groq_api_key es None
        client.groq_api_key = None
        
        print("Testing missing API Key logic...")
        try:
            client.generate("test prompt")
            assert False, "Should have raised ValueError"
        except ValueError as e:
            print(f"Caught expected exception: {e}")
            assert "Falta GROQ_API_KEY" in str(e)
            print("OK: Missing API key test passed!")

if __name__ == "__main__":
    test_groq_initialization()
    test_groq_generate_success()
    test_groq_generate_missing_key()
