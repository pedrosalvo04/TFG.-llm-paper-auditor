
---

## 7. Longitud de los 20 artículos evaluados (definición y tabla)

### Definición de la unidad y conversión
- **Qué se cuenta exactamente:** el número de caracteres (`len(paper_text)`) del texto **Markdown generado por Docling** (`result.document.export_to_markdown()` en `backend/services/pdf_parser.py`, procesando cada PDF en bloques de 5 páginas con `do_ocr=False` y `do_table_structure=True`). Este valor se almacena como `caracteres_leidos` en `MetricsCalculationSkill` y coincide exactamente entre `Gemini_Basico` y `Qwen_Basico`.
- **Conversión orientativa a tokens:** para unificar las secciones 4.5.2 (tokens) y 5.2.4 (caracteres) de la memoria, se recomienda usar **caracteres del Markdown de Docling** como unidad principal e indicar la equivalencia estándar para texto científico/Markdown en inglés (**`~1 token ≈ 4 caracteres`**).
  - *(Nota interna: en `backend/common/llm_client.py` el cliente de Groq aplica una heurística más conservadora de `1 token ≈ 3 caracteres` solo para evitar superar el límite TPM de Groq.)*
- **Comprobación de longitud máxima (`569k` vs. `500k`):** el valor correcto es **`568.870` caracteres (~569k)**, correspondiente a `Paper_13_Artificial Hivemind.pdf`. El valor `500k` es incorrecto.

### Tabla de longitudes de los 20 *papers*

| # | Artículo | Caracteres *(Markdown Docling)* | Tokens aprox. *(~4 chars/tok)* |
| :---: | :--- | :---: | :---: |
| 1 | `Paper_01_Gemma 2.pdf` | 73.466 | ~18.4k |
| 2 | `Paper_02_Phi-3 Technical Report.pdf` | 70.371 | ~17.6k |
| 3 | `Paper_03_OLMo Accelerating the Science of Language Models.pdf` | 88.952 | ~22.2k |
| 4 | `Paper_04_Attention Is All You Need.pdf` | 48.969 | ~12.2k |
| 5 | `Paper_05_Deep Residual Learning for Image Recognition.pdf` | 64.398 | ~16.1k |
| 6 | `Paper_06_Generative Adversarial Nets.pdf` | 30.416 | ~7.6k |
| 7 | `Paper_07_Gated Attention for Large Language Models.pdf` | 85.158 | ~21.3k |
| 8 | `Paper_08_LLaDA Large Language Diffusion Models.pdf` | 129.014 | ~32.3k |
| 9 | `Paper_09_Logical reasoning in latent activation spaces.pdf` | 90.066 | ~22.5k |
| 10 | `Paper_10_OLMo 2.pdf` | 248.573 | ~62.1k |
| 11 | `Paper_11_LLMs get lost in multi-turn conversation.pdf` | 156.326 | ~39.1k |
| 12 | `Paper_12_LiveCodeBench.pdf` | 112.564 | ~28.1k |
| 13 | **`Paper_13_Artificial Hivemind.pdf`** *(máx.)* | **568.870** | **~142.2k** |
| 14 | `Paper_14_KAN.pdf` | 147.169 | ~36.8k |
| 15 | `Paper_15_Transformers are inherently succinct.pdf` | 53.153 | ~13.3k |
| 16 | `Paper_16_SAM 2.pdf` | 172.737 | ~43.2k |
| 17 | `Paper_17_DeepSeek-R1.pdf` | 240.545 | ~60.1k |
| 18 | `Paper_18_Mamba.pdf` | 151.354 | ~37.8k |
| 19 | `Paper_19_Jamba.pdf` | 51.839 | ~13.0k |
| 20 | `Paper_20_Chameleon.pdf` | 98.976 | ~24.7k |

- **Mínimo:** `30.416` caracteres (`Paper_06_Generative Adversarial Nets.pdf`, ~7.6k tokens)
- **Máximo:** `568.870` caracteres (`Paper_13_Artificial Hivemind.pdf`, ~142.2k tokens)
- **Media:** `134.146` caracteres (~33.5k tokens)
