# Anexo: Prompt unificado de la arquitectura *baseline* (*single-prompt*)

Este documento recoge el *prompt* literal completo, el mecanismo de inyección de datos, la equivalencia entre ramas y los parámetros de inferencia utilizados en la arquitectura *baseline* (*single-prompt*), ya **unificada** entre `gemini-single-prompt` y `qwen2.5-single-prompt` (commit `f56f460` en `qwen2.5-single-prompt`).

> **Nota sobre `system prompt`:** Ninguna de las dos ramas define un `system prompt` o `system_instruction` separado. Todo se envía como un único bloque de texto en el campo de usuario (`contents=prompt` en Gemini; `"prompt": prompt` en Ollama).

---

## 1. Texto literal completo del *prompt* (idéntico en ambas ramas)

Fuente común: `backend/prompts/auditor/basic_audit.md` (hash de blob Git idéntico en ambas ramas: `a6d172bbf56b9a7e14768ab6c1c263c7b6da888a`), invocado mediante `backend/common/prompt_engine.py:get_basic_audit_prompt`.

- En `gemini-single-prompt`: desde `backend/skills/basic_skill.py` (`SinglePromptSkill.execute`).
- En `qwen2.5-single-prompt`: desde `backend/services/auditor.py` (`PaperAuditor.audit`).

````text
Act as a Senior AI Researcher and Meta-Reviewer. Your task is to perform a COMPLETE AUDIT of the provided scientific paper in a single step.

INPUT DATA:
=======================================================
PAPER TEXT (HIGH CONTEXT - PRIMARY SOURCE OF TRUTH):
CRITICAL: You MUST thoroughly read the following text. The answer is highly likely to be found here.
{paper_text}

=======================================================
CRITERIA SOURCE ({criteria_mode}):
{criteria_literal_text}
=======================================================

CRITICAL OBJECTIVE: 
You must synthesize a master JSON that evaluates the compliance for the requested items based on the Criteria Source.

=======================================================
COMPLIANCE EVALUATION RULES
=======================================================
Your task is to VALIDATE the transparency of the {criteria_mode} for all the criteria items provided in the CRITERIA SOURCE.
DO NOT produce any numeric score. Your output is a transparency audit, not a grade.

For every item you evaluate, you must create a root-level key with its name (e.g. "claims", "limitations").
For each item:
- "answer" MUST be exactly one of: "Yes", "No", or "N/A".

*** CRITICAL JUSTIFICATION INSTRUCTIONS ***
You MUST provide a HIGHLY DETAILED, EXHAUSTIVE justification for your decision. 
DO NOT BE BRIEF. Short or generic answers like "None", "Not found", or "Yes it is mentioned" are COMPLETELY UNACCEPTABLE. Take your time to write thorough, multi-sentence paragraphs.
- If "Yes" -> "evidence": You MUST extract a significant verbatim fragment from the paper AND thoroughly explain how it satisfies the rule.
- If "No" -> "justification": You MUST write a detailed paragraph explaining exactly what information is missing, why it is a transparency risk according to the official criteria, and map it to what the authors failed to provide.
- If "N/A" -> "justification": You MUST provide a 100% complete, highly technical explanation of why the item is not applicable based on the official definitions.

- In your explanation, you MUST explicitly connect two things:
  1. What you found (or didn't find) in the provided PAPER TEXT.
  2. The exact rationale from the "CRITERIA SOURCE" that led to your decision. Quote or paraphrase the relevant part of the rule to justify your assessment.

- "is_no_justified" MUST be true ONLY if the AUTHOR explicitly provides a technical or ethical reason for the omission in the paper.

=======================================================
RETURN JSON ONLY. NO OTHER TEXT. 
You MUST use this EXACT structure:

```json
{
  "extracted_info": {
    "paper_title": "TITLE HERE",
    "authors": "AUTHORS HERE",
    "paper_type": "AI/ML or INVALID_NOT_AI",
    "thought_process": "Brief summary of the paper's technical rigor"
  },
  "claims": {
    "answer": "Yes",
    "evidence": "Texto literal extenso y explicacion detallada...",
    "justification": "",
    "is_no_justified": false
  },
  "limitations": {
    "answer": "No",
    "evidence": "",
    "justification": "Falta explicar X, lo cual supone un riesgo porque...",
    "is_no_justified": true
  }
}
```
=======================================================
````

---

## 2. Inyección de variables y posible truncado

Ambas ramas utilizan `render_prompt(...)` de `backend/common/prompt_engine.py` (sustitución literal mediante `.replace()`) con las mismas tres variables y el mismo orden:

1. `{paper_text}`: texto completo del *paper* (se coloca **antes** que los criterios).
2. `{criteria_mode}`: `"neurips"` o `"free"`.
3. `{criteria_literal_text}`:
   - **Modo `neurips`:** concatena (separados por `"\n\n"`) las entradas de `NEURIPS_CRITERIA_LITERAL[item]` (`backend/common/neurips_criteria.py`) para los 16 ítems oficiales:
     `claims`, `limitations`, `theory_assumptions_proofs`, `experimental_result_reproducibility`, `open_access_data_code`, `experimental_setting_details`, `experiment_statistical_significance`, `experiments_compute_resource`, `code_of_ethics`, `broader_impacts`, `safeguards`, `licenses`, `assets`, `crowdsourcing_human_subjects`, `irb_approvals`, `declaration_llm_usage`.
     Inmediatamente después de `code_of_ethics`, se inserta el texto completo de `code of ethics.md` precedido por `"--- NEURIPS FULL CODE OF ETHICS ---\n"`.
     *(Tanto `backend/common/neurips_criteria.py` como `code of ethics.md` son idénticos entre ambas ramas.)*
   - **Modo `free`:** en `gemini-single-prompt`, una Fase 0 previa (`CriteriaExtractionSkill`) genera `custom_criteria` y lo formatea como `"CRITERION '{item}': {desc}"`. En `qwen2.5-single-prompt`, si se recibe `custom_criteria` usa el mismo formato; en caso contrario inserta directamente `criteria_text`.

- **Recorte o truncado en Python:** **No existe en ninguna de las dos ramas.** El texto del *paper* se inyecta íntegro.
- **Salvedad de infraestructura en Qwen 2.5:** `backend/common/llm_client.py` fija `"num_ctx": 16384` en la petición a Ollama. Si el *paper* + criterios + *prompt* superan los 16 384 tokens, el propio servidor Ollama truncará el contexto.

---

## 3. Equivalencia entre `gemini-single-prompt` y `qwen2.5-single-prompt`

**Sí, ambas ramas utilizan exactamente el mismo *prompt* y la misma construcción de criterios.**

| Aspecto | `gemini-single-prompt` | `qwen2.5-single-prompt` |
| --- | --- | --- |
| **Plantilla del *prompt*** | `backend/prompts/auditor/basic_audit.md` | `backend/prompts/auditor/basic_audit.md` *(idéntica)* |
| **Renderizado** | `prompt_engine.get_basic_audit_prompt(...)` | `prompt_engine.get_basic_audit_prompt(...)` *(idéntica)* |
| **Origen de los criterios** | `NEURIPS_CRITERIA_LITERAL` + `code of ethics.md` | `NEURIPS_CRITERIA_LITERAL` + `code of ethics.md` *(idénticos)* |
| **Orquestación** | `BasicAuditor` + `SinglePromptSkill` (`basic_skill.py`) | `PaperAuditor.audit` (`backend/services/auditor.py`) |
| **Validación `INVALID_NOT_AI`** | Sí (`invalid_paper: True`) | Sí (`error: "INVALID_PAPER_TYPE"`) |
| **Postprocesado de compatibilidad** | Devuelve `extracted_info` + `evaluation` | Conserva `extracted_info` y lo copia a `informacion_extraida` (para el frontend/PDF) + añade `metricas` |

---

## 4. Parámetros de llamada asociados (`EVALUATION_CONFIG`)

En **ambas ramas**, `backend/common/config.py` define exactamente el mismo diccionario `EVALUATION_CONFIG`:

```python
EVALUATION_CONFIG = {
    "response_mime_type": "application/json",
    "temperature": 0.0,
    "top_k": 40,
    "top_p": 0.95,
    "max_output_tokens": 16384
}
```

Aplicación efectiva en `backend/common/llm_client.py`:

| Parámetro | `EVALUATION_CONFIG` | `gemini-single-prompt` (Gemini SDK) | `qwen2.5-single-prompt` (Ollama HTTP API) |
| --- | --- | --- | --- |
| **Modelo efectivo** | `EVALUATION_MODEL_NAME = "gemini-3.1-flash-lite"` | `"gemini-3.1-flash-lite"` | `"qwen2.5"` *(forzado en `LLMClient.__init__` porque `"qwen2.5"` no está en `EVALUATION_MODEL_NAME`)* |
| `temperature` | `0.0` | `0.0` | `options.temperature = 0.0` |
| `top_k` | `40` | `40` | `options.top_k = 40` |
| `top_p` | `0.95` | `0.95` | `options.top_p = 0.95` |
| `max_output_tokens` | `16384` | `16384` | `options.num_predict = 16384` *(remapeado)* |
| `num_ctx` | *(no definido)* | *(no aplica)* | `options.num_ctx = 16384` *(fijado en `llm_client.py`)* |
| `format` / `response_mime_type` | `"application/json"` | `response_mime_type = "application/json"` | `payload.format = "json"` *(remapeado)* |

> **Excepción menor en `gemini-single-prompt`:** Solo cuando `criteria_mode == "free"`, la Fase 0 (`CriteriaExtractionSkill`) usa `AUDIT_CONFIG` (`temperature=0.0`, `top_k=1`, `top_p=0.1`, `max_output_tokens=16384`, `response_mime_type="application/json"`). La llamada *single-prompt* principal (`SinglePromptSkill`) siempre usa `EVALUATION_CONFIG`.

En ambos casos, los parámetros de la inferencia *single-prompt* **coinciden fielmente** con `EVALUATION_CONFIG` (salvo los remapeos propios de la API de Ollama y la adición de `num_ctx=16384` en `llm_client.py`).
