# Estadísticas de Evaluación del Auditor de Papers (NeurIPS 2026)

Análisis cuantitativo completo de las **4 configuraciones** evaluadas sobre **320 ítems** (**20 papers × 16 criterios** del checklist NeurIPS 2026), construido a partir de los archivos de evaluación manual y salidas crudas en [`Evaluación/`](file:///c:/Users/pedro/Documents/GitHub/TFG.-llm-paper-auditor/Evaluación/).

---

## 0. Fuentes canónicas y hallazgos de integridad de datos

Para garantizar trazabilidad total con [`calcular_puntuaciones.py`](file:///c:/Users/pedro/Documents/GitHub/TFG.-llm-paper-auditor/Evaluación/calcular_puntuaciones.py) y los paneles HTML de [`Evaluación/Análisis_Global/`](file:///c:/Users/pedro/Documents/GitHub/TFG.-llm-paper-auditor/Evaluación/Análisis_Global/), se emplearon las siguientes fuentes primarias:

| Configuración | Fuente canónica (valoraciones manuales) | Nota media verificada |
| :--- | :--- | :---: |
| **Gemini 3.1 Flash Lite (SOTA)** | [`Gemini_3.1_Flash_Lite/Valoraciones_Papers/`](file:///c:/Users/pedro/Documents/GitHub/TFG.-llm-paper-auditor/Evaluación/Gemini_3.1_Flash_Lite/Valoraciones_Papers) | **8,69 / 10** (86,88 %) |
| **Gemini 3.1 Flash Lite (Básico)** | [`Gemini_Basico/Resultados_Generaciones_Completas.md`](file:///c:/Users/pedro/Documents/GitHub/TFG.-llm-paper-auditor/Evaluación/Gemini_Basico/Resultados_Generaciones_Completas.md) | **6,05 / 10** (60,47 %) |
| **Qwen 2.5 7B (SOTA)** | [`Qwen2.5_7B/Valoraciones_Papers/`](file:///c:/Users/pedro/Documents/GitHub/TFG.-llm-paper-auditor/Evaluación/Qwen2.5_7B/Valoraciones_Papers) | **6,73 / 10** (67,34 %) |
| **Qwen 2.5 7B (Básico)** | [`Qwen_Basico/Resultados_Generaciones_Completas.md`](file:///c:/Users/pedro/Documents/GitHub/TFG.-llm-paper-auditor/Evaluación/Qwen_Basico/Resultados_Generaciones_Completas.md) | **2,98 / 10** (29,84 %) |

### Hallazgos detectados al auditar los archivos

1. **Errata de transcripción corregida en `Gemini 3.1 Flash Lite (SOTA)`, Paper 9, Ítem 3:** En [`Paper_09_Logical reasoning in latent activation spaces.md`](file:///c:/Users/pedro/Documents/GitHub/TFG.-llm-paper-auditor/Evaluación/Gemini_3.1_Flash_Lite/Valoraciones_Papers/Paper_09_Logical%20reasoning%20in%20latent%20activation%20spaces.md) y [`Gemini_3.1_Flash_Lite/Resultados_Generaciones_Completas.md`](file:///c:/Users/pedro/Documents/GitHub/TFG.-llm-paper-auditor/Evaluación/Gemini_3.1_Flash_Lite/Resultados_Generaciones_Completas.md) el campo `Valoración Auditor` figuraba por error como `Incorrecto`; se ha corregido a **`Yes`** conforme a la salida cruda [`auditoria_paper cientifico 9 (llm) correcto. Logical reasoning in latent activation spaces.md`](file:///c:/Users/pedro/Documents/GitHub/TFG.-llm-paper-auditor/Evaluación/Gemini_3.1_Flash_Lite/Auditor_Raw_Outputs/auditoria_paper%20cientifico%209%20(llm)%20correcto.%20Logical%20reasoning%20in%20latent%20activation%20spaces.md) y a `Mi Justificación` (*"Falso positivo persistente... Debió ser 'N/A'"*). Las métricas de este informe ya usaban `Yes`, por lo que no cambian.
2. **Desalineación de 9 ítems en `Qwen 2.5 7B (SOTA)` entre archivos:** Los ficheros individuales de `Valoraciones_Papers/` (fuente canónica que reproduce `6,73/10`, `215,5/320` en `graficas_errores.html` y `calcular_puntuaciones.py`) califican como **`Incorrecto` (0,0)** nueve ítems que en [`Qwen2.5_7B/Resultados_Generaciones_Completas.md`](file:///c:/Users/pedro/Documents/GitHub/TFG.-llm-paper-auditor/Evaluación/Qwen2.5_7B/Resultados_Generaciones_Completas.md) (instantánea previa, `6,88/10`) figuran como **`Medianamente correcto` (0,5)**: `P11-I14`, `P11-I16`, `P13-I7`, `P13-I8`, `P13-I12`, `P16-I15`, `P17-I5`, `P17-I14` y `P17-I16` (todos con justificaciones explícitas de degradación en `Valoraciones_Papers/` por *prompt leakage*, copia pasiva o contradicción lógica). En `Gemini 3.1 Flash Lite (SOTA)` hay **0 diferencias** entre `Valoraciones_Papers/` y su archivo consolidado.
3. **Colapso sistémico en `Qwen 2.5 7B (Básico)`:** En **5 de los 20 papers** (`P11`, `P12`, `P14`, `P17`, `P18`) el informe generado quedó vacío; en la evaluación manual sus 80 ítems fueron registrados como `N/A` sin justificación (`—`) y puntuados con `0,0` (`Incorrecto`).
4. **Etiqueta de metadato en salidas crudas de `Gemini_3.1_Flash_Lite/Auditor_Raw_Outputs/`:** Varios informes crudos de esa carpeta conservan `Modelo Local: qwen2.5` en la cabecera (p. ej. `P3`, `P4`, `P6`, `P11`), y los 20 conteos de caracteres Docling coinciden de forma **exacta** en `Gemini_Basico/Auditor_Raw_Outputs/`, `Qwen2.5_7B/Auditor_Raw_Outputs/`, `Qwen_Basico/Auditor_Raw_Outputs/` y [`graficas_correlacion.html`](file:///c:/Users/pedro/Documents/GitHub/TFG.-llm-paper-auditor/Evaluación/Análisis_Global/graficas_correlacion.html).
5. **Ausencia de fichero independiente de *ground truth*:** No existe un JSON/CSV previo con las 320 etiquetas de referencia `Yes / No / N/A`; la distribución real se reconstruye a partir de las 4 evaluaciones manuales según el protocolo transparente detallado en la Sección 1.

---

## 1. Distribución real (*ground truth*) y *baseline* trivial

### 1.1 Procedencia de las 320 etiquetas de referencia

Al cruzar los veredictos marcados como `Correcto (1,0)` y el texto de `Mi Justificación` en las 4 configuraciones sobre los 320 ítems:

| Origen de la etiqueta *ground truth* | Ítems | % del total |
| :--- | :---: | :---: |
| Única etiqueta avalada como `Correcto` por ≥ 2 configuraciones | 218 | 68,13 % |
| Única etiqueta avalada como `Correcto` por 1 configuración | 62 | 19,38 % |
| **Subtotal inequívoco** | **280** | **87,50 %** |
| Conflicto entre evaluaciones `Correcto` resuelto por mayoría estricta (todos 2–1 o 3–1, **0 empates**) | 13 | 4,06 % |
| Sin ningún `Correcto` (solo `0,5` / `0,0`), adjudicado a partir de `Mi Justificación` | 27 | 8,44 % |
| **Total** | **320** | **100,00 %** |

### 1.2 Recuento y porcentaje de clases (`n = 320`)

| Clase (*ground truth*) | Recuento | Porcentaje |
| :--- | :---: | :---: |
| **`Yes`** (Cumple) | **159** | **49,69 %** |
| **`No`** (No cumple) | **74** | **23,13 %** |
| **`N/A`** (No aplica) | **87** | **27,19 %** |
| **Total** | **320** | **100,00 %*** |

*\*49,69 + 23,13 + 27,19 = 100,01 % por redondeo a dos decimales.*

- **Acierto del *baseline* trivial (predecir siempre la clase mayoritaria `Yes`):** **`159 / 320 = 49,69 %`**.
  - `Gemini 3.1 Flash Lite (SOTA)`: **+38,75 pp** sobre el *baseline* trivial.
  - `Gemini 3.1 Flash Lite (Básico)`: **+20,94 pp** sobre el *baseline* trivial.
  - `Qwen 2.5 7B (SOTA)`: **+20,63 pp** sobre el *baseline* trivial.
  - `Qwen 2.5 7B (Básico)`: **−7,19 pp por debajo** del *baseline* trivial (42,50 % vs. 49,69 %).

### 1.3 Distribución *ground truth* por criterio (`n = 20` papers/criterio)

| # | Criterio NeurIPS 2026 | `Yes` | `No` | `N/A` |
| :---: | :--- | :---: | :---: | :---: |
| 1 | Claims | 20 | 0 | 0 |
| 2 | Limitations | 17 | 3 | 0 |
| 3 | Theory, Assumptions & Proofs | 7 | 0 | 13 |
| 4 | Experimental Result Reproducibility | 15 | 4 | 1 |
| 5 | Open Access to Data and Code | 14 | 5 | 1 |
| 6 | Experimental Setting / Details | 18 | 1 | 1 |
| 7 | Experiment Statistical Significance | 5 | 14 | 1 |
| 8 | Experiments Compute Resource | 11 | 8 | 1 |
| 9 | Code of Ethics | 11 | 8 | 1 |
| 10 | Broader Impacts | 11 | 5 | 4 |
| 11 | Safeguards | 2 | 1 | 17 |
| 12 | Licenses | 5 | 14 | 1 |
| 13 | Assets | 8 | 8 | 4 |
| 14 | Crowdsourcing & Human Subjects | 4 | 0 | 16 |
| 15 | IRB Approvals | 0 | 3 | 17 |
| 16 | Declaration of LLM Usage | 11 | 0 | 9 |

### 1.4 Análisis de sensibilidad de casos límite

Cambiar las adjudicaciones más discutibles entre los 27 ítems sin `Correcto` altera las concordancias globales en **≤ 0,63 pp** (ver Anexo A para la lista completa):

| Escenario alternativo | `Yes / No / N/A` | Gemini SOTA | Gemini Básico | Qwen SOTA | Qwen Básico |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Referencia adoptada** | 159 / 74 / 87 | 88,44 % | 70,63 % | 70,31 % | 42,50 % |
| `P1-I11` y `P2-I11` como `No` (en vez de `N/A`) | 159 / 76 / 85 | 88,44 % | 70,63 % | 70,31 % | 42,50 % |
| `P14-I13` y `P18-I13` como `Yes` (en vez de `No`) | 161 / 72 / 87 | 89,06 % | 71,25 % | 70,63 % | 42,50 % |
| `P16-I15` como `Yes` (en vez de `No`) | 160 / 73 / 87 | 88,75 % | 70,94 % | 70,63 % | 42,50 % |
| `P12-I9` como `No` (en vez de `Yes`) | 158 / 75 / 87 | 88,13 % | 70,31 % | 70,00 % | 42,50 % |
| *Subconjunto inequívoco* (`n = 280`) | — | **93,93 %** | **76,43 %** | **75,00 %** | **46,79 %** |

---

## 2. Métricas separadas por configuración

Se distinguen explícitamente tres magnitudes complementarias sobre los 320 ítems:
- **Concordancia de veredicto (`pred == GT`):** acierto estricto en la etiqueta `Yes / No / N/A` (sin `0,5`, sin penalizar la redacción de la justificación).
- **Calidad de justificación (escala `1 / 0,5 / 0`):** nota media asignada en la revisión manual (equivale a la métrica histórica de `calcular_puntuaciones.py` y las gráficas globales).
- **Aprobación estricta (`Mi Valoración = Correcto`):** % de ítems que reciben simultáneamente `1,0` (veredicto correcto **y** justificación válida sin alucinación, vaguedad ni *prompt leakage*).

### 2.1 Resumen global de las dos métricas y desglose `1 / 0,5 / 0`

| Configuración | Concordancia veredicto (`pred == GT`) | κ de Cohen | Macro-F1 | Calidad justificación (`1 / 0,5 / 0`) | Nota (/10) | `1,0` (`Correcto`) | `0,5` (`Medianam.`) | `0,0` (`Incorrecto`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Gemini 3.1 Flash Lite (SOTA)** | **88,44 %** (283/320) | **0,8115** | **0,8718** | **86,88 %** (278,0/320) | **8,69** | 269 (84,06 %) | 18 (5,63 %) | 33 (10,31 %) |
| **Gemini 3.1 Flash Lite (Básico)** | **70,63 %** (226/320) | **0,5254** | **0,6750** | **60,47 %** (193,5/320) | **6,05** | 178 (55,63 %) | 31 (9,69 %) | 111 (34,69 %) |
| **Qwen 2.5 7B (SOTA)** | **70,31 %** (225/320) | **0,5160** | **0,6605** | **67,34 %** (215,5/320) | **6,73** | 202 (63,13 %) | 27 (8,44 %) | 91 (28,44 %) |
| **Qwen 2.5 7B (Básico)** | **42,50 %** (136/320) | **0,1047** | **0,3978** | **29,84 %** (95,5/320) | **2,98** | 73 (22,81 %) | 45 (14,06 %) | 202 (63,13 %) |

> **Lectura clave:** Aunque `Gemini Básico` y `Qwen SOTA` están **prácticamente empatados en concordancia de veredicto** (70,63 % vs. 70,31 %), `Qwen SOTA` supera a `Gemini Básico` en **+6,88 pp** en calidad de justificación (67,34 % vs. 60,47 %). Esto se debe a que `Gemini Básico` acertó la etiqueta en **54 ítems** que fueron penalizados por justificaciones vacías (`—`), vagas o erróneas (frente a 27 penalizaciones en `Qwen SOTA` y solo 14 en `Gemini SOTA`).

### 2.2 Tabla comparativa de distribución, mínimos y discrepancias

Dado que un ítem individual solo toma valores `{100 %, 50 %, 0 %}`, los umbrales **100 %, ≥ 90 %, ≥ 80 %** se presentan tanto **por paper (`n = 20`)** como **por criterio de la rúbrica (`n = 16`)**, junto con los conteos exactos de discrepancias sobre los 320 ítems:

#### A) Calidad de justificación (escala `1 / 0,5 / 0`)

| Configuración | Media (DE papers) | Papers al 100 % | Papers ≥ 90 % | Papers ≥ 80 % | Mínimo (paper) | Criterios = 100 % | Criterios ≥ 90 % | Criterios ≥ 80 % | Mínimo (criterio) | Ítems < 1,0 (`0,5` + `0,0`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Gemini SOTA** | **86,88 %** (8,09 pp) | 10,0 % (2/20) | 40,0 % (8/20) | 80,0 % (16/20) | **71,88 %** (P1, P12) | 18,8 % (3/16) | 37,5 % (6/16) | 81,3 % (13/16) | 57,50 % (I12) | **51** (18 + 33) |
| **Gemini Básico** | **60,47 %** (13,80 pp) | 0,0 % (0/20) | 5,0 % (1/20) | 10,0 % (2/20) | **40,63 %** (P1, P7) | 6,3 % (1/16) | 31,3 % (5/16) | 43,8 % (7/16) | 10,00 % (I5) | **142** (31 + 111) |
| **Qwen SOTA** | **67,34 %** (15,56 pp) | 0,0 % (0/20) | 5,0 % (1/20) | 30,0 % (6/20) | **37,50 %** (P8) | 6,3 % (1/16) | 18,8 % (3/16) | 25,0 % (4/16) | 37,50 % (I12) | **118** (27 + 91) |
| **Qwen Básico** | **29,84 %** (21,47 pp) | 0,0 % (0/20) | 0,0 % (0/20) | 0,0 % (0/20) | **0,00 %** (5 papers) | 0,0 % (0/16) | 0,0 % (0/16) | 0,0 % (0/16) | 12,50 % (I11) | **247** (45 + 202) |

#### B) Concordancia de veredicto (`pred == GT`, sin `0,5`)

| Configuración | Media (DE papers) | Papers al 100 % | Papers ≥ 90 % | Papers ≥ 80 % | Mínimo (paper) | Criterios = 100 % | Criterios ≥ 90 % | Criterios ≥ 80 % | Mínimo (criterio) | Ítems discrepantes (`pred ≠ GT`) | `pred == GT` penalizados (< 1,0) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Gemini SOTA** | **88,44 %** (7,93 pp) | 15,0 % (3/20) | 45,0 % (9/20) | 90,0 % (18/20) | **75,00 %** (P1, P12) | 31,3 % (5/16) | 56,3 % (9/16) | 87,5 % (14/16) | 60,00 % (I12) | **37** (11,56 %) | 14 |
| **Gemini Básico** | **70,63 %** (12,18 pp) | 5,0 % (1/20) | 10,0 % (2/20) | 20,0 % (4/20) | **56,25 %** (P7, P13, P14) | 12,5 % (2/16) | 25,0 % (4/16) | 43,8 % (7/16) | 15,00 % (I5) | **94** (29,38 %) | 54 |
| **Qwen SOTA** | **70,31 %** (15,69 pp) | 5,0 % (1/20) | 10,0 % (2/20) | 35,0 % (7/20) | **43,75 %** (P8) | 6,3 % (1/16) | 18,8 % (3/16) | 31,3 % (5/16) | 40,00 % (I12) | **95** (29,69 %) | 27 |
| **Qwen Básico** | **42,50 %** (17,86 pp) | 0,0 % (0/20) | 0,0 % (0/20) | 5,0 % (1/20) | **12,50 %** (P17) | 0,0 % (0/16) | 0,0 % (0/16) | 0,0 % (0/16) | 20,00 % (I7) | **184** (57,50 %) | 66 |

*(Nota: debido a los 13 conflictos inter-evaluación resueltos por mayoría estricta, existen 0 ítems en Gemini SOTA, 6 en Gemini Básico, 4 en Qwen SOTA y 3 en Qwen Básico con `pred ≠ GT` que fueron originalmente valorados como `1,0` en su respectiva corrida.)*

---

## 3. Matrices de confusión 3×3 (`n = 320` por configuración)

Las **filas** corresponden a la referencia (*ground truth*) y las **columnas** a la predicción real del auditor. La diagonal principal suma exactamente la concordancia de veredicto (`pred == GT`).

### 3.1 Gemini 3.1 Flash Lite (SOTA) — 283/320 = 88,44 %

| Referencia \ Predicción | `Yes` | `No` | `N/A` | Total GT | Recall | F1 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`Yes`** | **151** | 8 | 0 | **159** | 94,97 % | 90,42 % |
| **`No`** | 19 | **54** | 1 | **74** | 72,97 % | 77,14 % |
| **`N/A`** | 5 | 4 | **78** | **87** | 89,66 % | 93,98 % |
| **Total predicho** | **175** | **66** | **79** | **320** | — | — |
| **Precisión** | 86,29 % | 81,82 % | 98,73 % | — | **Macro-F1** | **87,18 %** |

*Patrón de error principal:* 19 falsos `Yes` cuando la referencia era `No` (sobre todo alucinaciones de licencia `MIT` en I12 y confusión de alineamiento interno con salvaguardas en I11). Solo 1 omisión de `No → N/A` y 0 de `Yes → N/A`.

### 3.2 Gemini 3.1 Flash Lite (Básico) — 226/320 = 70,63 %

| Referencia \ Predicción | `Yes` | `No` | `N/A` | Total GT | Recall | F1 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`Yes`** | **121** | 6 | 32 | **159** | 76,10 % | 75,16 % |
| **`No`** | 33 | **32** | 9 | **74** | 43,24 % | 54,70 % |
| **`N/A`** | 9 | 5 | **73** | **87** | 83,91 % | 72,64 % |
| **Total predicho** | **163** | **43** | **114** | **320** | — | — |
| **Precisión** | 74,23 % | 74,42 % | 64,04 % | — | **Macro-F1** | **67,50 %** |

*Patrón de error principal:* fuerte sesgo hacia `N/A` por omisión (114 predicciones `N/A` vs. 87 reales, con 32 casos `Yes → N/A`) y alta tasa de falsos positivos `No → Yes` (33/74 = 44,59 %).

### 3.3 Qwen 2.5 7B (SOTA) — 225/320 = 70,31 %

| Referencia \ Predicción | `Yes` | `No` | `N/A` | Total GT | Recall | F1 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`Yes`** | **132** | 19 | 8 | **159** | 83,02 % | 79,04 % |
| **`No`** | 31 | **32** | 11 | **74** | 43,24 % | 46,04 % |
| **`N/A`** | 12 | 14 | **61** | **87** | 70,11 % | 73,05 % |
| **Total predicho** | **175** | **65** | **80** | **320** | — | — |
| **Precisión** | 75,43 % | 49,23 % | 76,25 % | — | **Macro-F1** | **66,05 %** |

*Patrón de error principal:* respecto al baseline básico recupera enormemente `Yes` (recall 83,02 % vs. 49,06 %) y `N/A` (70,11 % vs. 42,53 %), aunque mantiene baja discriminación en la clase minoritaria `No` (precision 49,23 %, recall 43,24 %; 31 falsos `No → Yes`).

### 3.4 Qwen 2.5 7B (Básico) — 136/320 = 42,50 %

| Referencia \ Predicción | `Yes` | `No` | `N/A` | Total GT | Recall | F1 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`Yes`** | **78** | 16 | 65 | **159** | 49,06 % | 53,42 % |
| **`No`** | 28 | **21** | 25 | **74** | 28,38 % | 31,34 % |
| **`N/A`** | 27 | 23 | **37** | **87** | 42,53 % | 34,58 % |
| **Total predicho** | **133** | **60** | **127** | **320** | — | — |
| **Precisión** | 58,65 % | 35,00 % | 29,13 % | — | **Macro-F1** | **39,78 %** |

*Patrón de error principal:* colapso masivo hacia `N/A` (127 predicciones `N/A`, en gran medida por los 80 ítems de los 5 papers vacíos `P11, P12, P14, P17, P18`) y confusión casi aleatoria entre las tres clases (κ = 0,1047).

---

## 4. Intervalos de confianza al 95 % (*bootstrap* por paper)

Se aplicó *cluster bootstrap* no paramétrico con **10.000 iteraciones** (`numpy.random.default_rng(42)`), remuestreando con reemplazo **los 20 papers completos** (preservando la correlación intra-paper entre los 16 criterios), método percentil [2,5 % – 97,5 %]:

| Configuración | Calidad justificación (`1/0,5/0`) | IC 95 % (EE) | Concordancia veredicto (`pred == GT`) | IC 95 % (EE) | Aprobación estricta (`1,0`) | IC 95 % (EE) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Gemini SOTA** | 86,88 % | **[83,28 %, 90,31 %]** (1,77 pp) | 88,44 % | **[85,00 %, 91,88 %]** (1,74 pp) | 84,06 % | **[80,00 %, 88,13 %]** (2,01 pp) |
| **Gemini Básico** | 60,47 % | **[54,84 %, 66,56 %]** (3,02 pp) | 70,63 % | **[65,63 %, 75,94 %]** (2,66 pp) | 55,63 % | **[49,38 %, 62,19 %]** (3,28 pp) |
| **Qwen SOTA** | 67,34 % | **[60,78 %, 74,06 %]** (3,39 pp) | 70,31 % | **[63,75 %, 77,19 %]** (3,43 pp) | 63,13 % | **[55,94 %, 70,63 %]** (3,69 pp) |
| **Qwen Básico** | 29,84 % | **[20,63 %, 39,06 %]** (4,69 pp) | 42,50 % | **[35,00 %, 50,31 %]** (3,91 pp) | 22,81 % | **[15,00 %, 30,94 %]** (4,06 pp) |

### Diferencias pareadas (*bootstrap* por pares sobre los 20 papers, 10.000 iter.)

| Comparación (A − B) | Δ Calidad justificación (IC 95 %) | ¿Excluye 0? | Δ Concordancia veredicto (IC 95 %) | ¿Excluye 0? |
| :--- | :---: | :---: | :---: | :---: |
| **Gemini SOTA − Gemini Básico** | **+26,41 pp** [+20,94, +31,72] | **Sí** | **+17,81 pp** [+13,13, +22,50] | **Sí** |
| **Gemini SOTA − Qwen SOTA** | **+19,53 pp** [+13,75, +25,16] | **Sí** | **+18,13 pp** [+12,19, +23,75] | **Sí** |
| **Qwen SOTA − Qwen Básico** | **+37,50 pp** [+25,31, +49,53] | **Sí** | **+27,81 pp** [+17,81, +37,81] | **Sí** |
| **Gemini Básico − Qwen SOTA** | **−6,88 pp** [−13,44, −0,31] | **Sí** | **+0,31 pp** [−6,56, +7,19] | **No** |

> **Conclusión inferencial:** El pipeline multi-etapa SOTA aporta mejoras estadísticamente significativas de **+26,41 pp** en Gemini y **+37,50 pp** en Qwen (calidad de justificación) frente a sus respectivos *single-prompt*. Además, **Qwen 2.5 7B (SOTA)** iguala estadísticamente en veredicto a **Gemini 3.1 Flash Lite (Básico)** y lo supera de forma significativa en calidad de justificación (IC 95 % excluye 0).

---

## 5. Correlación longitud del paper (caracteres Docling) vs. puntuación

Resumen de la variable longitud (`Evaluación/*/Auditor_Raw_Outputs` y `graficas_correlacion.html`):
- **`n = 20` papers:** mín. = **30.416** (`P6`), mediana = **94.521**, media = **134.146**, máx. = **568.870** (`P13`), total = **2.682.916** caracteres.
- **`n = 19` papers (sin Paper 13):** mín. = **30.416** (`P6`), mediana = **90.066**, media = **111.266**, máx. = **248.573** (`P10`).

### 5.1 Calidad de justificación (`1 / 0,5 / 0`, %) vs. caracteres Docling

| Configuración | Muestra | Pearson *r* (*p*-valor) | Spearman *ρ* (*p*-valor) | Pendiente (pp / 100k chars) | Pendiente (pp / char) | Intercepto (%) | *R²* |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Gemini SOTA** | `n = 20` | −0,0337 (*p* = 0,8879) | −0,2344 (*p* = 0,3198) | −0,23 (EE 1,60) | −2,29 × 10⁻⁶ | 87,18 % | 0,0011 |
| **Gemini SOTA** | `n = 19` | +0,0574 (*p* = 0,8155) | −0,1899 (*p* = 0,4362) | +0,77 (EE 3,24) | +7,68 × 10⁻⁶ | 86,15 % | 0,0033 |
| **Gemini Básico** | `n = 20` | −0,0616 (*p* = 0,7965) | −0,0451 (*p* = 0,8502) | −0,72 (EE 2,73) | −7,16 × 10⁻⁶ | 61,43 % | 0,0038 |
| **Gemini Básico** | `n = 19` | +0,2800 (*p* = 0,2457) | +0,0725 (*p* = 0,7681) | +6,24 (EE 5,19) | +6,24 × 10⁻⁵ | 54,24 % | 0,0784 |
| **Qwen SOTA** | `n = 20` | −0,0571 (*p* = 0,8111) | −0,0136 (*p* = 0,9546) | −0,75 (EE 3,08) | −7,48 × 10⁻⁶ | 68,35 % | 0,0033 |
| **Qwen SOTA** | `n = 19` | +0,1750 (*p* = 0,4736) | +0,0644 (*p* = 0,7934) | +4,45 (EE 6,08) | +4,45 × 10⁻⁵ | 62,97 % | 0,0306 |
| **Qwen Básico** | `n = 20` | −0,1869 (*p* = 0,4301) | **−0,5453 (*p* = 0,0129)** | −3,38 (EE 4,19) | −3,38 × 10⁻⁵ | 34,38 % | 0,0349 |
| **Qwen Básico** | `n = 19` | **−0,5730 (*p* = 0,0103)** | **−0,6519 (*p* = 0,0025)** | **−20,27** (EE 7,03) | −2,03 × 10⁻⁴ | 51,83 % | **0,3283** |

### 5.2 Concordancia de veredicto (`pred == GT`, %) vs. caracteres Docling

| Configuración | Muestra | Pearson *r* (*p*-valor) | Spearman *ρ* (*p*-valor) | Pendiente (pp / 100k chars) | Pendiente (pp / char) | Intercepto (%) | *R²* |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Gemini SOTA** | `n = 20` | −0,1732 (*p* = 0,4651) | −0,1707 (*p* = 0,4718) | −1,16 (EE 1,55) | −1,16 × 10⁻⁵ | 89,99 % | 0,0300 |
| **Gemini SOTA** | `n = 19` | +0,0216 (*p* = 0,9302) | −0,0910 (*p* = 0,7109) | +0,28 (EE 3,12) | +2,77 × 10⁻⁶ | 88,51 % | 0,0005 |
| **Gemini Básico** | `n = 20` | −0,1361 (*p* = 0,5672) | −0,0965 (*p* = 0,6857) | −1,40 (EE 2,40) | −1,40 × 10⁻⁵ | 72,50 % | 0,0185 |
| **Gemini Básico** | `n = 19` | +0,2117 (*p* = 0,3843) | +0,0412 (*p* = 0,8671) | +4,11 (EE 4,60) | +4,11 × 10⁻⁵ | 66,81 % | 0,0448 |
| **Qwen SOTA** | `n = 20` | +0,0608 (*p* = 0,7990) | +0,2080 (*p* = 0,3789) | +0,80 (EE 3,11) | +8,04 × 10⁻⁶ | 69,23 % | 0,0037 |
| **Qwen SOTA** | `n = 19` | +0,3211 (*p* = 0,1802) | +0,2703 (*p* = 0,2630) | +8,30 (EE 5,94) | +8,30 × 10⁻⁵ | 61,49 % | 0,1031 |
| **Qwen Básico** | `n = 20` | +0,1083 (*p* = 0,6494) | −0,1200 (*p* = 0,6143) | +1,63 (EE 3,52) | +1,63 × 10⁻⁵ | 40,31 % | 0,0117 |
| **Qwen Básico** | `n = 19` | −0,0958 (*p* = 0,6965) | −0,2225 (*p* = 0,3598) | −2,79 (EE 7,04) | −2,79 × 10⁻⁵ | 44,88 % | 0,0092 |

### 5.3 Interpretación del efecto *outlier* del Paper 13

- **Arquitectura SOTA y Gemini Básico:** No existe evidencia estadística de degradación con la longitud del documento en ninguno de los escenarios (`n = 20` ni `n = 19`; todos los *p* > 0,18). En `Gemini SOTA`, la pendiente pasa de −0,23 a +0,77 pp/100k chars al excluir el Paper 13, confirmando invarianza práctica frente a la extensión gracias al troceado y a las *skills* especializadas.
- **`Qwen 2.5 7B (Básico)` (calidad de justificación):** El Paper 13 (`Artificial Hivemind`, **568.870 chars**, puntuación **40,6 %**) actúa como un **punto de alto apalancamiento (*leverage*)** que atenúa artificialmente la correlación lineal de Pearson (*r* = −0,1869, *p* = 0,4301). Al excluirlo (`n = 19`), la degradación negativa emerge con fuerza estadísticamente significativa tanto en **Pearson (*r* = −0,5730, *p* = 0,0103)** como en **Spearman (*ρ* = −0,6519, *p* = 0,0025)**, con una pendiente de **−20,27 pp por cada 100.000 caracteres** (*R²* = 0,3283).
- *Nota de sensibilidad adicional:* Si además se excluyen los 5 papers colapsados (`P11, P12, P14, P17, P18`) en `Qwen Básico`, la media sube a **39,79 %** (`n = 15`) y la tendencia negativa persiste de forma moderada aunque ya sin significación estadística por el menor tamaño muestral (`n = 15`: *r* = −0,1342, *p* = 0,6334, *ρ* = −0,3438, *p* = 0,2096; `n = 14` sin `P13`: *r* = −0,3630, *p* = 0,2021, *ρ* = −0,4119, *p* = 0,1434, pendiente −9,31 pp/100k chars).

---

## Anexo A. Detalle de los 40 ítems no inequívocos (13 conflictos + 27 sin `Correcto`)

### A.1 Conflictos resueltos por mayoría estricta de votos `Correcto` (`13` ítems)

| Paper-Ítem | Criterio | Votos `Correcto` | Etiqueta GT |
| :--- | :--- | :--- | :---: |
| `P5-I2` | Limitations | `No`: 2 (GS, GB), `Yes`: 1 (QB) | **`No`** |
| `P5-I10` | Broader Impacts | `N/A`: 2 (GS, QS), `No`: 1 (GB) | **`N/A`** |
| `P6-I2` | Limitations | `Yes`: 2 (GS, QS), `No`: 1 (GB) | **`Yes`** |
| `P6-I13` | Assets | `N/A`: 2 (GS, QS), `No`: 1 (QB) | **`N/A`** |
| `P8-I9` | Code of Ethics | `Yes`: 2 (GS, GB), `No`: 1 (QB) | **`Yes`** |
| `P11-I8` | Experiments Compute Resource | `No`: 2 (GS, QS), `Yes`: 1 (GB) | **`No`** |
| `P15-I10` | Broader Impacts | `N/A`: 2 (GS, QS), `No`: 1 (GB) | **`N/A`** |
| `P17-I8` | Experiments Compute Resource | `Yes`: 2 (GS, GB), `No`: 1 (QS) | **`Yes`** |
| `P19-I6` | Experimental Setting / Details | `No`: 2 (GS, GB), `Yes`: 1 (QS) | **`No`** |
| `P19-I11` | Safeguards | `N/A`: 2 (GS, GB), `No`: 1 (QS) | **`N/A`** |
| `P20-I2` | Limitations | `Yes`: 2 (GS, QS), `No`: 1 (GB) | **`Yes`** |
| `P20-I8` | Experiments Compute Resource | `Yes`: 2 (GS, GB), `No`: 1 (QS) | **`Yes`** |
| `P20-I13` | Assets | `N/A`: 3 (GS, QS, QB), `No`: 1 (GB) | **`N/A`** |

### A.2 Ítems sin ningún `Correcto`, adjudicados desde `Mi Justificación` (`27` ítems)

| Paper-Ítem | Criterio | Etiqueta GT | Base textual resumida de la evaluación manual |
| :--- | :--- | :---: | :--- |
| `P1-I4` | Reproducibility | **`Yes`** | GS/QS: falso negativo por omitir pesos abiertos; GB/QB (0,5) con `Yes`. |
| `P1-I5` | Open Access | **`No`** | GS/QS (0,5): veredicto `No` correcto (corpus y código internos cerrados). |
| `P1-I11` | Safeguards | **`N/A`** | Modelo *open-weight* local sin controles de despliegue (ver sensibilidad). |
| `P2-I11` | Safeguards | **`N/A`** | Modelo *open-weight* local sin controles de despliegue (ver sensibilidad). |
| `P5-I3` | Theory | **`N/A`** | GS/QS/QB indican literalmente `N/A` (paper empírico). |
| `P7-I3` | Theory | **`N/A`** | GS/QS/QB indican literalmente `N/A` (paper empírico). |
| `P8-I5` | Open Access | **`Yes`** | GS/QB: falso negativo; URL pública en la primera página. |
| `P9-I3` | Theory | **`N/A`** | GS/QS/QB indican literalmente `N/A` (paper empírico). |
| `P9-I5` | Open Access | **`Yes`** | GS (0,5): veredicto `Yes` correcto (código/scripts en Apéndice H). |
| `P9-I11` | Safeguards | **`N/A`** | GS/QS/QB coinciden en exención `N/A` (investigación de base). |
| `P9-I13` | Assets | **`No`** | Nuevo dataset sintético `Rail2Country` sin Data Card. |
| `P11-I12` | Licenses | **`No`** | Alucinación de licencia `MIT` inexistente en el manuscrito. |
| `P11-I14` | Crowdsourcing | **`N/A`** | GS (0,5): deducción correcta (validación realizada por los propios autores). |
| `P11-I16` | LLM Usage | **`Yes`** | GS (0,5): LLMs como motor metodológico central (jueces/simuladores). |
| `P12-I5` | Open Access | **`Yes`** | GS/QS: error por ignorar URL pública `https://livecodebench.github.io/`. |
| `P12-I9` | Code of Ethics | **`Yes`** | GS/GB (0,5): veredicto positivo por cumplimiento de PI (ver sensibilidad). |
| `P12-I10` | Broader Impacts | **`No`** | GS/QS indican literalmente que *"la respuesta correcta era No"*. |
| `P13-I12` | Licenses | **`No`** | Alucinación de licencia `MIT` no mencionada en el manuscrito. |
| `P14-I9` | Code of Ethics | **`No`** | GS/GB/QS: el paper omite declaración ética. |
| `P14-I13` | Assets | **`No`** | Librería `pykan` sin ficha documental (análogo a `P4-I13`/`P19-I13`). |
| `P16-I14` | Crowdsourcing | **`Yes`** | GS/QS (0,5): dictamen afirmativo correcto (anotadores remunerados). |
| `P16-I15` | IRB Approvals | **`No`** | QS: revisión interna corporativa ≠ aprobación formal IRB (ver sensibilidad). |
| `P17-I12` | Licenses | **`No`** | Alucinación de licencia `MIT` inexistente en DeepSeek-R1. |
| `P18-I9` | Code of Ethics | **`No`** | GS/GB/QS: el paper omite menciones éticas. |
| `P18-I12` | Licenses | **`No`** | Alucinación de licencia `MIT` inexistente en Mamba. |
| `P18-I13` | Assets | **`No`** | Nuevo modelo Mamba sin Model Card (análogo a `P4-I13`/`P19-I13`). |
| `P20-I16` | LLM Usage | **`Yes`** | GS/QS (0,5): veredicto `Yes` defendible por uso de ShareGPT. |

---

## Anexo B. Tabla completa por paper (`n = 20`)

Valores expresados como **`Calidad justificación % (Concordancia veredicto %)`**:

| # | Paper | Chars Docling | Gemini SOTA | Gemini Básico | Qwen SOTA | Qwen Básico |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| 1 | Gemma 2 | 73.466 | 71,9 % (75,0 %) | 40,6 % (62,5 %) | 56,2 % (62,5 %) | 37,5 % (56,2 %) |
| 2 | Phi-3 Technical Report | 70.371 | 87,5 % (87,5 %) | 56,2 % (68,8 %) | 65,6 % (68,8 %) | 53,1 % (50,0 %) |
| 3 | OLMo Accelerating the Science of Language Models | 88.952 | 100,0 % (100,0 %) | 68,8 % (87,5 %) | 68,8 % (87,5 %) | 50,0 % (56,2 %) |
| 4 | Attention Is All You Need | 48.969 | 90,6 % (87,5 %) | 59,4 % (68,8 %) | 62,5 % (56,2 %) | 53,1 % (56,2 %) |
| 5 | Deep Residual Learning for Image Recognition | 64.398 | 90,6 % (93,8 %) | 59,4 % (68,8 %) | 71,9 % (68,8 %) | 40,6 % (31,2 %) |
| 6 | Generative Adversarial Nets | 30.416 | 96,9 % (100,0 %) | 59,4 % (62,5 %) | 71,9 % (68,8 %) | 62,5 % (56,2 %) |
| 7 | Gated Attention for Large Language Models | 85.158 | 93,8 % (93,8 %) | 40,6 % (56,2 %) | 50,0 % (56,2 %) | 18,8 % (18,8 %) |
| 8 | LLaDA Large Language Diffusion Models | 129.014 | 75,0 % (81,2 %) | 59,4 % (62,5 %) | 37,5 % (43,8 %) | 46,9 % (62,5 %) |
| 9 | Logical reasoning in latent activation spaces | 90.066 | 78,1 % (81,2 %) | 59,4 % (68,8 %) | 53,1 % (62,5 %) | 56,2 % (62,5 %) |
| 10 | OLMo 2 | 248.573 | 100,0 % (100,0 %) | 96,9 % (100,0 %) | 96,9 % (100,0 %) | 34,4 % (81,2 %) |
| 11 | LLMs get lost in multi-turn conversation | 156.326 | 87,5 % (93,8 %) | 50,0 % (62,5 %) | 81,2 % (93,8 %) | 0,0 % (25,0 %) |
| 12 | LiveCodeBench | 112.564 | 71,9 % (75,0 %) | 62,5 % (75,0 %) | 53,1 % (56,2 %) | 0,0 % (25,0 %) |
| 13 | Artificial Hivemind | **568.870** | 84,4 % (81,2 %) | 46,9 % (56,2 %) | 56,2 % (62,5 %) | 40,6 % (56,2 %) |
| 14 | KAN | 147.169 | 84,4 % (81,2 %) | 50,0 % (56,2 %) | 84,4 % (81,2 %) | 0,0 % (31,2 %) |
| 15 | Transformers are inherently succinct | 53.153 | 87,5 % (87,5 %) | 68,8 % (81,2 %) | 87,5 % (87,5 %) | 21,9 % (31,2 %) |
| 16 | SAM 2 | 172.737 | 90,6 % (93,8 %) | 68,8 % (75,0 %) | 84,4 % (87,5 %) | 15,6 % (31,2 %) |
| 17 | DeepSeek-R1 | 240.545 | 87,5 % (87,5 %) | 65,6 % (75,0 %) | 56,2 % (62,5 %) | 0,0 % (12,5 %) |
| 18 | Mamba | 151.354 | 84,4 % (81,2 %) | 50,0 % (62,5 %) | 53,1 % (56,2 %) | 0,0 % (31,2 %) |
| 19 | Jamba | 51.839 | 90,6 % (93,8 %) | 87,5 % (93,8 %) | 71,9 % (56,2 %) | 37,5 % (37,5 %) |
| 20 | Chameleon | 98.976 | 84,4 % (93,8 %) | 59,4 % (68,8 %) | 84,4 % (87,5 %) | 28,1 % (37,5 %) |
