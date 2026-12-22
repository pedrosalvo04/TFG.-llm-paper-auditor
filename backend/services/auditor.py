import time
import json
import os
from backend.common.llm_client import LLMClient
from backend.common.config import (
    EVALUATION_CONFIG,
    EVALUATION_MODEL_NAME
)
from backend.common.prompt_engine import get_basic_audit_prompt
from backend.common.neurips_criteria import NEURIPS_CRITERIA_LITERAL
from backend.common.logger import get_logger

logger = get_logger(__name__)


class PaperAuditor:
    """Auditor de reproducibilidad en papers científicos usando arquitectura baseline (single-prompt)"""
    
    def __init__(self):
        """Inicializa el auditor con un solo cliente LLM y sin skills especializados"""
        self.evaluation_llm = LLMClient(model_name=EVALUATION_MODEL_NAME, generation_config=EVALUATION_CONFIG)
        logger.info(f"✅ Auditor baseline inicializado.")

    def _log_status(self, msg, phase_index=None, status_callback=None):
        """Reporta el progreso tanto al logger como al callback del frontend."""
        logger.info(msg)
        if status_callback:
            try:
                status_callback(msg, phase_index)
            except TypeError:
                status_callback(msg)

    def _build_criteria_literal_text(self, criteria_mode="neurips", criteria_text=None, custom_criteria=None):
        """Construye el texto literal de criterios con la misma lógica que gemini-single-prompt (basic_skill.py)."""
        criteria_literal_list = []
        if criteria_mode == "free" and custom_criteria:
            for item, desc in custom_criteria.items():
                criteria_literal_list.append(f"CRITERION '{item}': {desc}")
        elif criteria_mode == "free":
            criteria_literal_list.append(criteria_text or "No se proporcionaron criterios.")
        else:
            all_items = [
                'claims', 'limitations',
                'theory_assumptions_proofs', 'experimental_result_reproducibility',
                'open_access_data_code', 'experimental_setting_details',
                'experiment_statistical_significance', 'experiments_compute_resource',
                'code_of_ethics', 'broader_impacts',
                'safeguards', 'licenses',
                'assets', 'crowdsourcing_human_subjects',
                'irb_approvals', 'declaration_llm_usage'
            ]
            for item in all_items:
                if item in NEURIPS_CRITERIA_LITERAL:
                    criteria_literal_list.append(NEURIPS_CRITERIA_LITERAL[item])

                # Inyectar el texto completo del Código de Ética si corresponde
                if item == "code_of_ethics":
                    ethics_path = os.path.join(os.path.dirname(__file__), '..', '..', 'code of ethics.md')
                    try:
                        with open(ethics_path, 'r', encoding='utf-8') as f:
                            ethics_text = f.read()
                            criteria_literal_list.append("--- NEURIPS FULL CODE OF ETHICS ---\n" + ethics_text)
                            logger.info("📜 Código de Ética completo añadido a las instrucciones.")
                    except Exception as e:
                        logger.warning(f"⚠️ No se pudo leer 'code of ethics.md': {e}")

        return "\n\n".join(criteria_literal_list)

    def audit(self, paper_text, status_callback=None, criteria_mode="neurips", criteria_text=None):
        """
        Analiza el paper usando el mismo prompt único (basic_audit.md) que la rama gemini-single-prompt.
        """
        caracteres = len(paper_text)
        self._log_status(f"🚀 Iniciando auditoría BASELINE (Single-Prompt). Tamaño: {caracteres} caracteres. Modo: {criteria_mode}", phase_index=0, status_callback=status_callback)
        start_time = time.time()
        
        try:
            # 1. Construir prompt unificado (idéntico a gemini-single-prompt)
            self._log_status("📑 Fase Única: Analizando el paper en una sola llamada masiva al LLM...", phase_index=1, status_callback=status_callback)

            criteria_literal_text = self._build_criteria_literal_text(
                criteria_mode=criteria_mode,
                criteria_text=criteria_text
            )
            prompt = get_basic_audit_prompt(paper_text, criteria_mode, criteria_literal_text)

            # 2. Llamada LLM
            response = self.evaluation_llm.generate(prompt)
            
            # 3. Procesar y limpiar respuesta
            self._log_status("📊 Procesando resultados y limpiando JSON...", phase_index=2, status_callback=status_callback)
            
            result_text = response.text.strip()
            
            # Limpiar posible markdown json backticks
            if result_text.startswith("```json"):
                result_text = result_text[7:]
            elif result_text.startswith("```"):
                result_text = result_text[3:]
            if result_text.endswith("```"):
                result_text = result_text[:-3]
                
            result_text = result_text.strip()
            
            try:
                final_result = json.loads(result_text)
            except json.JSONDecodeError as e:
                logger.error(f"Error parseando el JSON devuelto por el LLM: {e}")
                logger.error(f"Texto devuelto: {result_text[:500]}...")
                return {"error": "El LLM no devolvió un JSON válido. Revisa los logs para más detalles."}

            # Verificar si se devolvió info de extracción con paper no válido
            extracted_info = final_result.get("extracted_info", {})
            if isinstance(extracted_info, dict) and extracted_info.get("paper_type", "").startswith("INVALID"):
                logger.warning(f"❌ Paper rechazado: {extracted_info.get('invalid_reason', 'Not ML/AI paper')}")
                return {
                    "error": "INVALID_PAPER_TYPE",
                    "message": extracted_info.get("invalid_reason", "Este sistema solo evalúa papers de ML/AI"),
                    "paper_type": extracted_info.get("paper_type", "Unknown")
                }

            # Mantener compatibilidad con el frontend/PDF de qwen2.5-single-prompt
            if "informacion_extraida" not in final_result and isinstance(extracted_info, dict):
                final_result["informacion_extraida"] = extracted_info

            execution_time = round(time.time() - start_time, 2)
            
            # Añadir las métricas que el frontend espera
            final_result["metricas"] = {
                "tiempo_segundos": execution_time,
                "caracteres_leidos": caracteres
            }
            
            self._log_status(f"✅ Auditoría completada en {execution_time} segundos", phase_index=3, status_callback=status_callback)
            return final_result

        except Exception as e:
            end_time = time.time()
            logger.error(f"❌ Error durante la auditoría tras {round(end_time - start_time, 2)}s: {str(e)}")
            return {"error": str(e)}
