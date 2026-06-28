"""Punto de entrada principal de la aplicación"""
import streamlit as st
from frontend.utils.system_config import setup_environment
from frontend.config import PAGE_TITLE

# 1. Configuración de entorno y página (DEBE ser lo primero)
setup_environment()
st.set_page_config(
    page_title=PAGE_TITLE,
    layout="wide",
    page_icon="🔬"
)

# 2. Importaciones de configuración y estilos
from frontend.styles.custom_css import apply_custom_styles
from frontend.utils.session_state import initialize_session_state

# 3. Inicialización con pantalla de carga
if 'initialized' not in st.session_state:
    from frontend.components.loader import render_initial_loader
    loading_placeholder = render_initial_loader()
    
    apply_custom_styles()
    initialize_session_state()
    
    st.session_state.initialized = True
    loading_placeholder.empty()
else:
    apply_custom_styles()
    initialize_session_state()

from frontend.components.sidebar import render_sidebar

from frontend.components.header import render_header
from frontend.components.file_uploader import extract_text_from_file, run_audit
from frontend.components.audit_results import render_audit_results, generate_report
from frontend.utils.pdf_generator import generate_pdf_report
from frontend.components.sota_section import render_sota_analysis

render_sidebar()
render_header()

# 5. Configuración de la Auditoría
st.subheader("Configuración")

selected_model = st.radio(
    "Modelo de IA / Inferencia:",
    options=[
        "qwen2.5", 
        "llama3.1", 
        "groq:llama-3.1-8b-instant", 
        "groq:llama-3.3-70b-versatile",
        "groq:meta-llama/llama-4-scout-17b-16e-instruct"
    ],
    format_func=lambda x: {
        "qwen2.5": "Ollama: Qwen 2.5 (Local - Recomendado)",
        "llama3.1": "Ollama: Llama 3.1 8B (Local)",
        "groq:llama-3.1-8b-instant": "Groq: Llama 3.1 8B Instant (Nube - Rápido)",
        "groq:llama-3.3-70b-versatile": "Groq: Llama 3.3 70B Versatile (Nube - Alta precisión)",
        "groq:meta-llama/llama-4-scout-17b-16e-instruct": "Groq: Llama 4 Scout 17B (Nube - Última generación)"
    }.get(x, x)
)


criteria_mode = st.radio(
    "Selecciona el modo de evaluación:",
    options=["neurips", "free"],
    format_func=lambda x: "NeurIPS 2026 (Por defecto)" if x == "neurips" else "Criterios Libres"
)

criteria_text = None
if criteria_mode == "free":
    from frontend.components.file_uploader import extract_text_from_file_generic
    criteria_file = st.file_uploader(
        "Sube el documento con los criterios (PDF, TXT o Markdown)", 
        type=["pdf", "txt", "md"],
        key="criteria_uploader"
    )
    if criteria_file:
        criteria_text = extract_text_from_file_generic(criteria_file)
        if not criteria_text:
            st.warning("No se pudo extraer texto del archivo de criterios.")
    else:
        st.info("Sube un archivo con los criterios de evaluación para continuar.")

st.markdown("---")
# Carga de Documento Principal
uploaded_files = st.file_uploader(
    "Sube el/los artículos científicos a auditar (PDF, TXT o Markdown)", 
    type=["pdf", "txt", "md"],
    accept_multiple_files=True
)

# Solo ejecutar si tenemos papers y, si es modo free, también los criterios
can_run = uploaded_files and len(uploaded_files) > 0 and (criteria_mode == "neurips" or (criteria_mode == "free" and criteria_text))

if can_run:
    if 'completed_audits' not in st.session_state:
        st.session_state.completed_audits = set()

    any_new_processed = False

    for uploaded_file in uploaded_files:
        current_file_hash = f"{uploaded_file.name}_{criteria_mode}_{selected_model}"
        if criteria_mode == "free" and criteria_file:
            current_file_hash += f"_{criteria_file.name}"
            
        if current_file_hash not in st.session_state.completed_audits:
            st.markdown(f"### 🔄 Procesando: {uploaded_file.name}")
            
            # Preparar session_state para este archivo
            st.session_state.archivo_actual = uploaded_file.name
            st.session_state.uploaded_file_obj = uploaded_file
            st.session_state.resultado = None
            
            from frontend.components.file_uploader import extract_text_from_file_generic
            md_text = extract_text_from_file_generic(uploaded_file)
            st.session_state.md_text = md_text

            if md_text:
                st.session_state.audit_in_progress = True
                run_audit(md_text, criteria_mode, criteria_text, selected_model)
                st.session_state.audit_in_progress = False
                
                st.session_state.completed_audits.add(current_file_hash)
                any_new_processed = True
                
    if any_new_processed:
        st.success("✅ Todos los documentos nuevos han sido procesados y guardados en tu escritorio.")

    # Permitir forzar recálculo del documento actual (tomamos el último como referencia para la UI)
    if st.button("🔄 Nueva Auditoría / Forzar Recálculo (borrar caché)"):
        st.session_state.completed_audits.clear()
        st.session_state.resultado = None
        st.rerun()

    # Resultados y herramientas adicionales (se mostrará el del último archivo procesado)
    resultado = st.session_state.get('resultado')
    md_text = st.session_state.get('md_text')
    
    if resultado:
        if "error" in resultado or "evaluation_error" in resultado:
            error_msg = resultado.get("error") or resultado.get("evaluation_error")
            st.error(f"❌ Error: {error_msg}")
        elif resultado.get("claims") or resultado.get("limitations") or len(resultado) > 5:
            last_uploaded_file = st.session_state.get('uploaded_file_obj')
            puntuacion = render_audit_results(resultado, last_uploaded_file)
            render_sota_analysis(md_text)
            
            st.markdown("---")
            st.subheader("📄 Descargar Informe")
            col_md, col_pdf = st.columns(2)
            
            with col_md:
                reporte_md = generate_report(resultado, last_uploaded_file, puntuacion)
                from backend.common.config import VERIFICATION_MODEL_NAME
                import os
                model_for_filename = selected_model if 'selected_model' in locals() else VERIFICATION_MODEL_NAME
                base_filename = os.path.splitext(last_uploaded_file.name)[0]
                st.download_button(
                    label="📥 Descargar Informe Markdown (.md)",
                    data=reporte_md,
                    file_name=f"auditoria_{model_for_filename}_{base_filename}.md",
                    mime="text/markdown",
                    use_container_width=True
                )
                
            with col_pdf:
                with st.spinner("Compilando PDF..."):
                    try:
                        reporte_pdf = generate_pdf_report(resultado, last_uploaded_file, puntuacion)
                        from backend.common.config import VERIFICATION_MODEL_NAME
                        import os
                        model_for_filename = selected_model if 'selected_model' in locals() else VERIFICATION_MODEL_NAME
                        base_filename = os.path.splitext(last_uploaded_file.name)[0]
                        st.download_button(
                            label="📥 Descargar Informe PDF (.pdf)",
                            data=reporte_pdf,
                            file_name=f"auditoria_{model_for_filename}_{base_filename}.pdf",
                            mime="application/pdf",
                            use_container_width=True
                        )
                    except Exception as pdf_error:
                        st.error(f"Error al generar PDF: {str(pdf_error)}")
