"""Cliente LLM compartido para todos los servicios (Versión Local - Ollama)"""
import requests
from dataclasses import dataclass
from backend.common.logger import get_logger

logger = get_logger(__name__)

@dataclass
class LLMResponse:
    text: str

class LLMClient:
    """Cliente reutilizable para interactuar con Ollama local o Groq Cloud"""
    
    def __init__(self, model_name="qwen2.5", generation_config=None):
        """
        Inicializa el cliente LLM con configuración para Ollama o Groq.
        
        Args:
            model_name: Nombre del modelo a usar (ej: 'qwen2.5', 'groq:llama-3.1-8b-instant')
            generation_config: Diccionario con configuración de generación (temperatura, etc.)
        """
        self.generation_config = generation_config or {}
        
        # Detectar el proveedor basándose en el prefijo o modelo
        if model_name and (model_name.startswith("groq:") or "groq" in model_name.lower()):
            self.provider = "groq"
            # Si tiene prefijo "groq:", lo eliminamos para obtener el nombre real del modelo en Groq
            if model_name.startswith("groq:"):
                self.model_name = model_name.split("groq:")[1]
            else:
                self.model_name = model_name
            
            # Inicializar cliente de Groq
            import os
            self.groq_api_key = os.getenv("GROQ_API_KEY")
            if not self.groq_api_key:
                logger.warning("⚠️ GROQ_API_KEY no encontrada en variables de entorno.")
                self.groq_client = None
            else:
                from groq import Groq
                self.groq_client = Groq(api_key=self.groq_api_key)
            logger.info(f"✅ Cliente LLM inicializado: {self.model_name} (Groq Cloud)")
        else:
            self.provider = "ollama"
            # Forzamos qwen2.5 si no se especifica o si viene un modelo de gemini por defecto
            if not model_name or "gemini" in model_name.lower():
                self.model_name = "qwen2.5"
            else:
                self.model_name = model_name
                
            self.api_url = "http://localhost:11434/api/generate"
            logger.info(f"✅ Cliente LLM inicializado: {self.model_name} (Local - Ollama)")
            
            # Verificar si Ollama está en ejecución
            self._check_ollama_status()
            
    def _check_ollama_status(self):
        """Verifica que el demonio de Ollama esté en ejecución y avisa si no lo está."""
        import streamlit as st
        try:
            # Endpoint base de Ollama para verificar estado
            requests.get("http://localhost:11434/", timeout=2)
        except requests.exceptions.RequestException:
            error_msg = "⚠️ OLLAMA NO ESTÁ EN EJECUCIÓN. Asegúrate de iniciar Ollama en tu máquina (puerto 11434)."
            logger.warning(error_msg)
            try:
                st.warning(error_msg, icon="⚠️")
            except Exception:
                pass
    
    def generate(self, prompt):
        """
        Genera contenido usando el modelo seleccionado (Ollama local o Groq Cloud).
        Fuerza la salida en formato JSON y maneja errores correspondientes.
        """
        if self.provider == "groq":
            return self._generate_groq(prompt)
        else:
            return self._generate_ollama(prompt)

    def _generate_groq(self, prompt):
        """Genera contenido usando la API de Groq"""
        import streamlit as st
        
        if not self.groq_api_key or not self.groq_client:
            error_msg = "Falta GROQ_API_KEY en el archivo .env. Por favor, añádela para usar los modelos de Groq."
            logger.error(f"❌ {error_msg}")
            try:
                st.error(f"❌ {error_msg}", icon="🚨")
            except Exception:
                pass
            raise ValueError(error_msg)

        # Construir los mensajes para el endpoint de chat/completions de Groq
        messages = [
            {
                "role": "system",
                "content": "You are a scientific paper auditing assistant. You must output valid, well-structured JSON only."
            },
            {
                "role": "user",
                "content": prompt
            }
        ]
        
        # Estimar tokens de entrada de forma más conservadora (1 token ~ 3.0 caracteres)
        approx_input_tokens = int(len(prompt) / 3.0)
        
        # Mapeo de parámetros para Groq
        params = {
            "model": self.model_name,
            "messages": messages,
            "response_format": {"type": "json_object"}  # Forzar JSON
        }
        
        requested_max = 4096
        if self.generation_config:
            if "temperature" in self.generation_config:
                params["temperature"] = self.generation_config["temperature"]
            if "top_p" in self.generation_config:
                params["top_p"] = self.generation_config["top_p"]
            if "max_output_tokens" in self.generation_config:
                requested_max = self.generation_config["max_output_tokens"]
                
        # Determinar el límite TPM del modelo en Groq (Free Tier)
        if "8b" in self.model_name.lower():
            tpm_limit = 6000
            safety_margin = 250
        elif "70b" in self.model_name.lower():
            tpm_limit = 12000
            safety_margin = 350
        elif "scout" in self.model_name.lower():
            tpm_limit = 30000
            safety_margin = 500
        else:
            tpm_limit = 15000
            safety_margin = 350
            
        # Calcular el máximo de generación permitido para no exceder el TPM
        available_max = tpm_limit - approx_input_tokens - safety_margin
        
        if available_max < 800:
            error_msg = f"El prompt es demasiado largo ({approx_input_tokens} tokens) para el límite de {tpm_limit} TPM del modelo {self.model_name}, no queda espacio para generar el JSON."
            logger.error(f"❌ {error_msg}")
            raise ValueError(error_msg)
            
        clamped_max = min(requested_max, available_max)
        params["max_tokens"] = clamped_max
                
        import time
        max_retries = 3
        retry_delay = 20 # Start with 20s
        
        for attempt in range(max_retries):
            try:
                logger.info(f"Iniciando generación con Groq: {self.model_name}... (Intento {attempt + 1}/{max_retries})")
                completion = self.groq_client.chat.completions.create(**params)
                response_text = completion.choices[0].message.content
                return LLMResponse(text=response_text)
                
            except Exception as e:
                error_msg = str(e)
                # Handle rate limit and TPM errors
                if "rate_limit_exceeded" in error_msg.lower() or "429" in error_msg or "413" in error_msg:
                    if attempt < max_retries - 1:
                        wait_time = retry_delay * (attempt + 1)
                        logger.warning(f"⚠️ Límite de Groq alcanzado. Esperando {wait_time}s antes de reintentar...")
                        try:
                            st.warning(f"⏳ Límite de Groq alcanzado. Esperando {wait_time}s para reintentar...", icon="⏳")
                        except Exception:
                            pass
                        time.sleep(wait_time)
                        continue
                
                final_error = f"Error en la petición a Groq: {error_msg}"
                logger.error(f"❌ {final_error}")
                try:
                    st.error(f"❌ {final_error}", icon="🚨")
                except Exception:
                    pass
                raise Exception(final_error)

    def _generate_ollama(self, prompt):
        """Genera contenido usando el modelo local Ollama"""
        import streamlit as st
        
        # Preparamos el payload base
        payload = {
            "model": self.model_name,
            "prompt": prompt,
            "stream": False,
            "format": "json"  # Forzar salida en formato JSON estructurado (Ollama lo soporta nativamente)
        }
        
        # Opciones base obligatorias para lectura de documentos
        options = {
            "num_ctx": 8192  # 8k tokens de ventana de contexto
        }
        
        # Si generation_config tiene parámetros compatibles, los mapeamos a 'options' en Ollama
        if self.generation_config:
            if "temperature" in self.generation_config:
                options["temperature"] = self.generation_config["temperature"]
            if "top_p" in self.generation_config:
                options["top_p"] = self.generation_config["top_p"]
            if "top_k" in self.generation_config:
                options["top_k"] = self.generation_config["top_k"]
            if "max_output_tokens" in self.generation_config:
                options["num_predict"] = self.generation_config["max_output_tokens"]
                
        payload["options"] = options

        try:
            logger.info(f"Iniciando generación con modelo local: {self.model_name}...")
            
            # Realizamos la petición HTTP a Ollama sin timeout para inferencia local pesada
            response = requests.post(self.api_url, json=payload, timeout=None)
            response.raise_for_status()
            
            result = response.json()
            
            # Ollama devuelve la respuesta en la clave 'response'
            # Envolvemos el resultado en LLMResponse para mantener compatibilidad con response.text
            return LLMResponse(text=result.get("response", ""))
            
        except requests.exceptions.ConnectionError:
            error_msg = "No se pudo conectar a Ollama. Por favor, verifica que el demonio de Ollama esté ejecutándose (localhost:11434)."
            logger.error(f"❌ {error_msg}")
            try:
                st.error(f"❌ {error_msg}", icon="🚨")
            except Exception:
                pass
            raise ConnectionError(error_msg)
            
        except requests.exceptions.RequestException as e:
            error_msg = f"Error en la petición a Ollama: {str(e)}"
            logger.error(f"❌ {error_msg}")
            try:
                st.error(f"❌ {error_msg}", icon="🚨")
            except Exception:
                pass
            raise Exception(error_msg)

