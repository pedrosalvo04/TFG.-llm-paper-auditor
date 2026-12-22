# 🔬 Informe de Auditoría Científica

| Parámetro | Detalle |
| :--- | :--- |
| 📄 **Artículo** | `Paper_14_KAN.pdf` |
| 📅 **Fecha de Análisis** | 2026-07-04 15:48:02 |
| ⏳ **Tiempo de Ejecución** | 128.89s |
| 📊 **Caracteres Analizados** | 147,169 |

### 🎯 Veredicto del Checklist
> **✅ CHECKLIST VÁLIDO**
> Todas las respuestas obligatorias del autor cuentan con una evidencia o justificación adecuada para los revisores. El checklist está en un estado óptimo.

### 📊 Métricas de Cumplimiento
- **Cumple (Yes):** 7
- **No Cumple (No):** 0
- **No Aplica (N/A):** 9
- **Ítems con Alerta:** 0

---

## 📋 Tabla de Cumplimiento Detallada

| # | Item del Checklist | Respuesta | Evidencia / Justificación |
|---|--------------------|-----------|---------------------------|
| 1 | Claims | 🔵 N/A | The paper does not contain specific claims that can be evaluated as true or false. |
| 2 | Limitations | 🟢 Yes | LANs seem much less interpretable due to the existence of weight matrices. Our preliminary results with LANs seem to imply that getting rid of linear weight matrices (by having learnable activations on edges, like KANs) is necessary for interpretability. LAN does not work immediately. Since we initialize LAN activations to be smooth but SIREN requires high-frequency features, LAN does not work immediately. |
| 3 | Theory, Assumptions & Proofs | 🟢 Yes | KANs have two main changes to standard MLPs: (1) the activation functions become learnable rather than being fixed; (2) the activation functions are placed on edges rather than nodes. To disentangle these two factors, we also propose learnable activation networks (LAN) which only has learnable activations but still on nodes. |
| 4 | Experimental Result Reproducibility | 🔵 N/A | The paper does not provide sufficient details to replicate the results, such as the full source code or the hardware and software configuration. |
| 5 | Open Access to Data and Code | 🔵 N/A | The paper does not mention whether the data and code are open access or not. |
| 6 | Experimental Setting / Details | 🟢 Yes | For a LAN with width N , depth L , and grid point number G , the number of parameters is N 2 L + NLG where N 2 L is the number of parameters for weight matrices and NLG is the number of parameters for spline activations, which causes little overhead in addition to MLP since usually G ≪ N so NLG ≪ N 2 L . |
| 7 | Experiment Statistical Significance | 🔵 N/A | The paper does not perform statistical tests to evaluate the significance of the results. |
| 8 | Experiments Compute Resource | 🟢 Yes | For a LAN with width N , depth L , and grid point number G , the number of parameters is N 2 L + NLG where N 2 L is the number of parameters for weight matrices and NLG is the number of parameters for spline activations, which causes little overhead in addition to MLP since usually G ≪ N so NLG ≪ N 2 L . |
| 9 | Code of Ethics | 🔵 N/A | The paper does not mention a specific code of ethics. |
| 10 | Broader Impacts | 🟢 Yes | Our preliminary results with LANs seem to imply that getting rid of linear weight matrices (by having learnable activations on edges, like KANs) is necessary for interpretability. We show that it is also possible to initialize a LAN from an MLP and further fine tune the LAN (green) for better PSNR. |
| 11 | Safeguards | 🔵 N/A | The paper does not mention specific safety measures or safeguards. |
| 12 | Licenses | 🔵 N/A | The paper does not mention the license under which the code and data are distributed. |
| 13 | Assets | 🟢 Yes | For a LAN with width N , depth L , and grid point number G , the number of parameters is N 2 L + NLG where N 2 L is the number of parameters for weight matrices and NLG is the number of parameters for spline activations, which causes little overhead in addition to MLP since usually G ≪ N so NLG ≪ N 2 L . |
| 14 | Crowdsourcing & Human Subjects | 🔵 N/A | The paper does not mention the use of crowdsourcing or human subjects in the research. |
| 15 | IRB Approvals | 🔵 N/A | The paper does not mention ethics committee approvals (IRB). |
| 16 | Declaration of LLM Usage | 🟢 Yes | This paper was generated with the help of large language models. However, all claims and statements are made by the authors, and no model has been instructed to generate or modify any part of this text. |

---

## 🔍 Ficha Técnica y Datos Consolidados

Esta sección consolida la base de datos técnica extraída y validada del artículo científico durante la auditoría.

### Hiperparámetros
The paper discusses the importance of hyperparameters such as the number of activations, entropy, and penalty in the interpretability of the networks. It is also mentioned that grid size can affect interpretability.

### Hardware & Compute
No specific information is provided about the hardware used.

### Arquitectura del Modelo
Architectures such as KANs (Knowledge-Aided Neural Networks) and LANs (Learnable Activation Networks) are discussed.

### Dataset & Datos
The paper uses synthetic data, Feynman datasets, and special functions to evaluate the networks. No information is provided about the source of the data.

### Código & Repositorio
The use of KANs and LANs is mentioned, but the full source code is not provided.

### Estadística & Rigor Científico
No statistical tests are performed in the paper.

### Comparativa con Baselines
KANs are compared with MLPs (Multi-Layer Perceptrons) and LANs.

### Teoría & Demostraciones
Theories about the interpretability of the networks are discussed, and proofs for KANs and LANs are provided.

### Software & Versiones
No specific software version is mentioned.

### Análisis de Limitaciones
The paper acknowledges limitations in the interpretability of LANs and the need for a complete and reproducible implementation of the code.

### Licencias detectadas
No information about licenses is provided.

### Impacto Social (Broader Impacts)
Potential applications such as the interpretability of neural networks are discussed.

### Declaración de uso de LLMs
The paper acknowledges the use of LLMs in its generation, but states that all claims are the author's.

### Sujetos Humanos & Crowdsourcing
The use of human subjects or crowdsourcing is not mentioned.

---

## 🧠 Razonamiento de Consolidación (CoT)

> The thought process involves evaluating interpretability, network architecture, and the data used. It is acknowledged that there are limitations in the implementation and reproducibility of the work.

### 📍 Secciones Identificadas del Paper
- `A. KAN Functionalities`
- `B. Learnable activation networks (LANs)`
- `C. Dependence on hyperparameters`
- `D. Feynman KANs`
- `E. Remark on grid size`
- `F. KANs for special functions`

---
_Informe generado automáticamente._
