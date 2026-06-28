import json
import re
from typing import Any, Dict
from backend.skills.base_skill import BaseSkill
from backend.common.config import REDUCE_MODEL_NAME
from backend.common.prompt_engine import (
    get_extraction_prompt, 
    get_section_mapping_prompt,
    get_evaluation_high_context_prompt,
    get_map_extraction_prompt,
    get_reduce_extraction_prompt,
    get_extraction_assistance_helps,
    get_criteria_extraction_prompt
)
from backend.common.neurips_criteria import NEURIPS_CRITERIA_LITERAL
from langchain_text_splitters import RecursiveCharacterTextSplitter



class CriteriaExtractionSkill(BaseSkill):
    """Skill para extraer criterios de evaluación desde un texto libre subido por el usuario"""
    
    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        # Si no está en modo libre, simplemente no hace nada
        if context.get('criteria_mode') != 'free':
            return {'custom_criteria': None}
            
        criteria_text = context.get('criteria_text')
        if not criteria_text:
            self.log_execution("No se proporcionó texto de criterios en modo libre", level="warning")
            return {'custom_criteria': {}}
            
        if not self.llm_client:
            self.log_execution("No hay cliente LLM configurado para CriteriaExtractionSkill", level="error")
            return {'custom_criteria': {}}
            
        self.log_execution("📑 [Fase 0] Extrayendo criterios personalizados del documento subido...")
        prompt = get_criteria_extraction_prompt(criteria_text)
        
        try:
            response = self.llm_client.generate(prompt)
            raw_text = response.text.strip()
            custom_criteria = self.parse_json_response(raw_text)
            
            if custom_criteria and isinstance(custom_criteria, dict):
                self.log_execution(f"✅ Extraídos {len(custom_criteria)} criterios personalizados.")
                return {'custom_criteria': custom_criteria}
            else:
                self.log_execution("⚠️ El modelo no devolvió un diccionario JSON válido para los criterios.", level="warning")
                return {'custom_criteria': {}}
                
        except Exception as e:
            self.log_execution(f"❌ Error en la extracción de criterios: {str(e)}", level="error")
            return {'custom_criteria': {}}

class InformationExtractionSkill(BaseSkill):
    """Skill para extraer información estructurada del paper usando LLM"""
    
    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        if not self.validate_context(context, ['paper_text']):
            return {'extracted_info': {}}
        
        if not self.llm_client:
            self.log_execution("No hay cliente LLM configurado", level="error")
            return {'extracted_info': {}}
        
        self.log_execution("🔍 Iniciando Análisis General (Map-Reduce + CoT + Context Mapping)...")
        paper_text = context['paper_text']
        
        try:
            # 1. Fase MAP (Extracción Segmentada por Secciones)
            self.log_execution("🧠 [Fase MAP] Segmentando paper por secciones lógicas...")
            
            # Identificar secciones (líneas que empiezan con #) generadas por Docling
            # Usamos una expresión regular que busque el inicio de línea con #
            import re
            paper_text_norm = paper_text.replace('\r\n', '\n')
            sections = re.split(r'\n(?=#+ )', '\n' + paper_text_norm)
            sections = [s.strip() for s in sections if s.strip()]
            
            # NUEVO: Guardar las secciones como diccionario para la Fase 1.5
            paper_sections_dict = {}
            for s in sections:
                lines = s.split('\n')
                if lines:
                    title = lines[0].strip()
                    # El contenido es todo lo que hay DESPUÉS de la primera línea (el título)
                    content = '\n'.join(lines[1:]).strip()
                    
                    if not title.startswith('#'):
                        # Si no hay un encabezado claro (ej. primer fragmento sin #), le asignamos uno por defecto
                        # y el contenido es el bloque entero
                        title = "General Context / Abstract"
                        content = s.strip()
                    
                    # Manejar posibles títulos duplicados (ej. varios "Conclusion" en distintas partes)
                    if title in paper_sections_dict:
                        paper_sections_dict[title] += "\n\n" + content
                    else:
                        paper_sections_dict[title] = content
            context['paper_sections'] = paper_sections_dict

            
            # Determinar el límite de caracteres por chunk según el modelo
            max_chunk_chars = 25000
            delay_between_requests = 2
            max_fragments = 4 # Por defecto intentamos mantener en 4
            
            if self.llm_client and self.llm_client.provider == "groq":
                if "8b" in self.llm_client.model_name.lower():
                    # 11000 caracteres (~3500 tokens). Groq suma Input + Output = Total. Si Total > 6000, crashea.
                    max_chunk_chars = 11000 
                    delay_between_requests = 2 # Dejamos que el llm_client maneje los rate limits con sus retries
                    max_fragments = 10 # Permitir más fragmentos para no crear chunks gigantes
                elif "70b" in self.llm_client.model_name.lower():
                    max_chunk_chars = 18000 # Reducido para evitar límite de 12000 TPM (~6000 tokens por petición)
                    delay_between_requests = 12 # Dar un poco más de margen
                    max_fragments = 8
            else:
                # Para modelos locales (Ollama), forzamos exactamente un máximo de 4 fases Map
                # Ponemos un límite de caracteres inalcanzable para que no se corten los trozos extra
                max_chunk_chars = 1000000
                delay_between_requests = 0
                max_fragments = 4
                    
            if len(sections) > 1:
                total_chars = sum(len(s) for s in sections)
                # Intentamos dividir en 4 partes, pero si eso excede nuestro max_chunk_chars, usamos max_chunk_chars
                target = min(total_chars / 4, max_chunk_chars)
                fragments = []
                current_fragment = ""
                
                for section in sections:
                    if len(current_fragment) + len(section) > target and len(fragments) < (max_fragments - 1):
                        if current_fragment:
                            fragments.append(current_fragment)
                            current_fragment = section
                        else:
                            # Caso borde: una sola sección es más grande que el target
                            fragments.append(section[:max_chunk_chars]) # Truncar si es absolutamente necesario
                            current_fragment = ""
                    else:
                        if current_fragment:
                            # Prevenir que el último chunk crezca infinitamente
                            if len(current_fragment) + len(section) > max_chunk_chars * 1.1:
                                fragments.append(current_fragment)
                                current_fragment = section
                            else:
                                current_fragment += "\n\n" + section
                        else:
                            current_fragment = section
                            
                if current_fragment:
                    fragments.append(current_fragment)
                
                self.log_execution(f"📄 Paper dividido en {len(fragments)} secciones lógicas (basadas en Docling).")
            else:
                # Fallback: Chunks más manejables si no hay estructura de secciones clara
                self.log_execution("⚠️ No se detectaron secciones claras. Usando fallback de segmentación por caracteres.")
                splitter = RecursiveCharacterTextSplitter(chunk_size=max_chunk_chars, chunk_overlap=1500)
                fragments = splitter.split_text(paper_text)
                fragments = fragments[:max_fragments]
                self.log_execution(f"📄 Paper dividido en {len(fragments)} bloques (fallback).")
            
            map_results = []
            import time
            for i, fragment in enumerate(fragments):
                self.log_execution(f"⚙️ Procesando Bloque {i+1}...")
                prompt = get_map_extraction_prompt(fragment)
                
                try:
                    # Usar el método generate que ya tiene lógica de reintento para 503
                    response = self.llm_client.generate(prompt)
                    raw_text = response.text.strip()
                    
                    try:
                        fragment_data = self.parse_json_response(raw_text)
                        map_results.append(fragment_data)
                    except Exception as e:
                        self.log_execution(f"⚠️ Error parseando fragmento {i+1}: {str(e)}", level="warning")
                    
                    # Pequeña pausa para no saturar la cuota RPM o TPM
                    if i < len(fragments) - 1:
                        if delay_between_requests > 5:
                            self.log_execution(f"⏳ Esperando {delay_between_requests}s para respetar límites de API...")
                        time.sleep(delay_between_requests)
                except Exception as e:
                    self.log_execution(f"⚠️ Error en fragmento {i+1}: {str(e)}", level="warning")
            
            if not map_results:
                self.log_execution("❌ No se pudo extraer información de ningún fragmento.", level="error")
                return {'extracted_info': {}, 'extraction_error': "Map phase produced no results"}

            # 2. Fase REDUCE (Consolidación)
            self.log_execution(f"🧠 [Fase REDUCE] Consolidando {len(map_results)} extracciones con {REDUCE_MODEL_NAME}...")

            # OPTIMIZACIÓN DE TOKENS: Podar map_results siempre para evitar exceder los límites de contexto (8k)
            pruned_map_results = []
            for m in map_results:
                pruned = {}
                for k, v in m.items():
                    # Eliminar solo las citas que son muy extensas y redundantes
                    if k in ['quotes']:
                        continue
                        
                    # Mantener el CoT (Chain of Thought), truncando ligeramente solo si es excepcionalmente largo
                    if k == 'thought_process':
                        if isinstance(v, str) and len(v) > 3000:
                            pruned[k] = v[:3000] + "... [TRUNCATED]"
                        else:
                            pruned[k] = v
                        continue
                        
                    # Truncar otras cadenas muy largas
                    if isinstance(v, str) and len(v) > 1000:
                        pruned[k] = v[:1000] + "... [TRUNCATED]"
                    elif isinstance(v, list) and len(v) > 5:
                        pruned[k] = v[:5] # Limitar listas a primeros 5 elementos
                    else:
                        pruned[k] = v
                pruned_map_results.append(pruned)
            reduce_prompt = get_reduce_extraction_prompt(pruned_map_results)
            
            try:
                # Usar el método generate para reintentos automáticos
                response = self.llm_client.generate(reduce_prompt)
                raw_text = response.text.strip()
            except Exception as e:
                self.log_execution(f"❌ Error en fase REDUCE: {str(e)}", level="error")
                return {'extracted_info': {}, 'extraction_error': f"Error in REDUCE: {str(e)}"}

            try:
                extracted_info = self.parse_json_response(raw_text)
            except Exception as e:
                self.log_execution(f"❌ Error parseando consolidación final: {str(e)}", level="error")
                return {'extracted_info': {}, 'extraction_error': f"JSON parse error in REDUCE: {str(e)}"}
            
            # Validar si el paper es ML/AI
            if extracted_info.get('paper_type', '').startswith('INVALID'):
                self.log_execution("❌ Paper no válido: No es ML/AI", level="error")
                return {
                    'extracted_info': extracted_info,
                    'invalid_paper': True,
                    'invalid_reason': extracted_info.get('invalid_reason', 'Not ML/AI paper')
                }
            
            # Asegurar que campos críticos existan para el frontend
            if 'thought_process' not in extracted_info:
                extracted_info['thought_process'] = "Resumen de consolidación no generado por el modelo."
            if 'context_mapping' not in extracted_info:
                # Reconstrucción manual si el modelo falló pero tenemos los MAP
                all_sections = []
                for m in map_results:
                    sections = m.get('context_mapping', [])
                    if isinstance(sections, list):
                        all_sections.extend(sections)
                extracted_info['context_mapping'] = list(set(all_sections)) if all_sections else ["General Context"]

            self.log_execution("✅ Análisis general completado con Map-Reduce")
            return {
                'extracted_info': extracted_info, 
                'invalid_paper': False,
                'map_steps': map_results,
                'reduce_step': extracted_info
            }
        except Exception as e:
            self.log_execution(f"❌ Error crítico en extracción general Map-Reduce: {str(e)}", level="error")
            return {'extracted_info': {}, 'extraction_error': str(e)}


class SectionMappingSkill(BaseSkill):
    """Skill para mapear los títulos de docling a los items de alto contexto."""
    
    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        paper_sections_dict = context.get('paper_sections', {})
        if not paper_sections_dict:
            self.log_execution("No hay secciones detectadas para mapear.", level="warning")
            return {'section_mapping': {}}
            
        if not self.llm_client:
            self.log_execution("No hay cliente LLM configurado para SectionMappingSkill", level="error")
            return {'section_mapping': {}}
            
        self.log_execution("🗺️ [Fase 1.5] Mapeando títulos de Docling con items de alto contexto...")
        
        criteria_mode = context.get('criteria_mode', 'neurips')
        custom_criteria = context.get('custom_criteria', {})
        
        section_titles = list(paper_sections_dict.keys())
        prompt = get_section_mapping_prompt(
            section_titles, 
            criteria_dict=custom_criteria, 
            criteria_mode=criteria_mode
        )
        
        try:
            response = self.llm_client.generate(prompt)
            raw_text = response.text.strip()
            
            try:
                mapping = self.parse_json_response(raw_text)
                self.log_execution("✅ Mapeo de secciones completado")
                return {'section_mapping': mapping}
            except Exception as e:
                self.log_execution(f"❌ Error parseando JSON de mapeo: {str(e)}", level="error")
                return {'section_mapping': {}}
                
        except Exception as e:
            self.log_execution(f"❌ Error general en mapeo: {str(e)}", level="error")
            return {'section_mapping': {}}

class NeurIPSComplianceSkill(BaseSkill):
    """Skill para evaluar el cumplimiento del checklist NeurIPS 2026 usando LLM"""
    
    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        extracted_info = context.get('extracted_info') or {}
        section_mapping = context.get('section_mapping') or {}
        paper_sections = context.get('paper_sections') or {}
        
        if not extracted_info:
            return {'evaluation': {}}
        
        if not self.llm_client:
            self.log_execution("No hay cliente LLM configurado", level="error")
            return {'evaluation': {}}
            
        final_evaluation = {}
        helps = get_extraction_assistance_helps(extracted_info)
        
        # EVALUACIÓN HIGH CONTEXT EN PAREJAS (Dinámico)
        criteria_mode = context.get('criteria_mode', 'neurips')
        custom_criteria = context.get('custom_criteria') or {}
        
        if criteria_mode == 'free' and custom_criteria:
            all_items = list(custom_criteria.keys())
            self.log_execution(f"📊 Evaluando {len(all_items)} ítems personalizados.")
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
        
        groups = [all_items[i:i + 2] for i in range(0, len(all_items), 2)]
        
        for i, group in enumerate(groups):
            self.log_execution(f"📊 Evaluando grupo {i+1}/{len(groups)} de items en alto contexto...")
            
            # Recopilar secciones relevantes sin duplicados
            relevant_titles = set()
            for item in group:
                titles = section_mapping.get(item, [])
                if isinstance(titles, list):
                    relevant_titles.update(titles)
            
            # Construir texto inyectado
            injected_text = ""
            for title in relevant_titles:
                title_clean = title.strip().lower()
                for real_title, content in paper_sections.items():
                    real_title_clean = real_title.strip().lower()
                    if title_clean in real_title_clean or real_title_clean in title_clean:
                        injected_text += f"\n\n=== {real_title} ===\n{content}"
            
            if not injected_text.strip():
                injected_text = "No se encontraron secciones específicas mapeadas para estos items. Revisa el resumen general."
                
            # Extraer textos literales de NeurIPS para los items a evaluar
            criteria_literal_list = []
            for item in group:
                if criteria_mode == 'free' and custom_criteria:
                    criteria_literal_list.append(f"CRITERION '{item}': {custom_criteria.get(item, '')}")
                else:
                    if item in NEURIPS_CRITERIA_LITERAL:
                        criteria_literal_list.append(NEURIPS_CRITERIA_LITERAL[item])
                    
                    # Inyectar el texto completo del Código de Ética si corresponde
                    if item == "code_of_ethics":
                        import os
                        ethics_path = os.path.join(os.path.dirname(__file__), '..', '..', 'code of ethics.md')
                        try:
                            with open(ethics_path, 'r', encoding='utf-8') as f:
                                ethics_text = f.read()
                                criteria_literal_list.append("--- NEURIPS FULL CODE OF ETHICS ---\n" + ethics_text)
                                self.log_execution("📜 Código de Ética completo inyectado en el prompt.")
                        except Exception as e:
                            self.log_execution(f"⚠️ No se pudo leer 'code of ethics.md': {e}", level="warning")
            
            criteria_literal_text = "\n\n".join(criteria_literal_list)
            
            label = "personalizados" if criteria_mode == 'free' else "de NeurIPS"
            self.log_execution(f"🔍 Items {group}: Inyectando {len(criteria_literal_list)} descripciones literales {label}.")
                
            prompt = get_evaluation_high_context_prompt(extracted_info, group, injected_text, criteria_literal_text, criteria_mode)
            try:
                response = self.llm_client.generate(prompt)
                raw_text = response.text.strip()
                group_eval = self.parse_json_response(raw_text)
                
                # Normalización robusta para grupos
                normalized = {}
                if isinstance(group_eval, dict):
                    # Verificar si las claves del grupo están en el primer nivel
                    if any(k in group_eval for k in group):
                        normalized = group_eval
                    else:
                        # Buscar en niveles anidados
                        for val in group_eval.values():
                            if isinstance(val, dict) and any(k in val for k in group):
                                normalized = val
                                break
                elif isinstance(group_eval, list):
                    for item in group_eval:
                        if isinstance(item, dict):
                            # Si es un dict con claves de items
                            if any(k in item for k in group):
                                normalized.update(item)
                            # Si es un dict tipo {"item": "claims", "answer": "Yes"}
                            elif "item" in item and item["item"] in group:
                                normalized[item["item"]] = item
                
                if normalized:
                    final_evaluation.update(normalized)
                    self.log_execution(f"✅ Grupo {i+1} completado: {len(normalized)} ítems recuperados.")
                else:
                    self.log_execution(f"⚠️ Grupo {i+1} no devolvió ítems válidos en el formato esperado.", level="warning")
                    self.log_execution(f"🔍 Raw LLM Output (Grupo {i+1}): {raw_text[:500]}...", level="warning")
            except Exception as e:
                self.log_execution(f"❌ Error en evaluación grupo {i+1}: {str(e)}", level="error")

        self.log_execution("✅ Evaluación completada")
        return {
            'evaluation': final_evaluation,
            'evaluation_helps': helps # Para visualización en el frontend
        }

class MetricsCalculationSkill(BaseSkill):
    """Skill para calcular métricas de la auditoría"""
    
    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        if not self.validate_context(context, ['paper_text']):
            return {'metrics': {}}
        
        self.log_execution("Calculando métricas...")
        
        paper_text = context['paper_text']
        metrics = {
            "tiempo_segundos": context.get('execution_time', 0),
            "caracteres_leidos": len(paper_text)
        }
        
        self.log_execution("✅ Métricas calculadas")
        return {'metrics': metrics}


class MetadataAggregationSkill(BaseSkill):
    """Skill para agregar metadatos de la auditoría"""
    
    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        self.log_execution("Agregando metadatos y construyendo resultado final...")
        
        evaluation = context.get('evaluation', {})
        
        result = {
            "informacion_extraida": context.get('extracted_info', {}),
            "metricas": context.get('metrics', {}),
            "general_analysis_map": context.get('general_analysis_map', []),
            "general_analysis_reduce": context.get('general_analysis_reduce', {}),
            "hybrid_triage_fragments": context.get('hybrid_triage_fragments', []),
            "evaluation_helps": context.get('evaluation_helps', {}),
            "criteria_mode": context.get('criteria_mode', 'neurips'),
            "custom_criteria": context.get('custom_criteria', {})
        }
        
        # Añadir todos los resultados de evaluación dinámicamente
        for k, v in evaluation.items():
            result[k] = v
        
        self.log_execution("✅ Resultado final construido correctamente")
        return result


