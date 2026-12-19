#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de cálculo y validación de puntuaciones de papers para auditoría.
Reglas de puntuación:
- Correcto: 1.0 punto
- Medianamente correcto: 0.5 puntos
- Incorrecto: 0.0 puntos

Analiza estrictamente los 16 primeros ítems de cada paper (Ítems 1 a 16).
"""

import os
import re
import glob
from typing import Dict, List, Tuple, Optional

# Definición de modelos y sus fuentes de datos primarias
MODELS_CONFIG = [
    {
        "name": "Gemini 3.1 Flash Lite",
        "type": "folder",
        "path": "Evaluación/Gemini_3.1_Flash_Lite/Valoraciones_Papers",
        "fallback_summary": "Evaluación/Gemini_3.1_Flash_Lite/Resultados_Generaciones_Completas.md"
    },
    {
        "name": "Gemini 3.1 Flash (Básico)",
        "type": "file",
        "path": "Evaluación/Gemini_Basico/Resultados_Generaciones_Completas.md"
    },
    {
        "name": "Qwen 2.5",
        "type": "folder",
        "path": "Evaluación/Qwen2.5_7B/Valoraciones_Papers",
        "fallback_summary": "Evaluación/Qwen2.5_7B/Resultados_Generaciones_Completas.md"
    },
    {
        "name": "Qwen 2.5 Básico",
        "type": "file",
        "path": "Evaluación/Qwen_Basico/Resultados_Generaciones_Completas.md"
    }
]

def score_valuation(raw_text: str) -> float:
    """Asigna puntuación a la valoración textual."""
    val = raw_text.strip().lower()
    if "medianamente" in val:
        return 0.5
    elif "incorrecto" in val:
        return 0.0
    elif "correcto" in val:
        return 1.0
    return 0.0

def parse_items_from_text(text: str) -> Dict[int, Tuple[float, str]]:
    """
    Extrae exactamente los 16 primeros ítems (Ítem 1 al 16) de un texto de paper.
    Retorna un diccionario: {item_num: (puntos, texto_valoración)}
    """
    items = {}
    for item_num in range(1, 17):
        pattern = rf'\*\*Ítem\s+{item_num}\.[\s\S]*?Mi Valoración:\s*([^\n\r]*)'
        match = re.search(pattern, text)
        if match:
            raw_val = match.group(1).strip()
            pts = score_valuation(raw_val)
            items[item_num] = (pts, raw_val)
        else:
            items[item_num] = (0.0, "NO ENCONTRADO")
    return items

def process_folder(folder_path: str) -> Dict[int, Dict]:
    """Procesa una carpeta de archivos individuales por paper (Paper_*.md)."""
    files = sorted(glob.glob(os.path.join(folder_path, "Paper_*.md")))
    results = {}
    for fpath in files:
        fname = os.path.basename(fpath)
        m = re.search(r'Paper_(\d+)', fname)
        if not m:
            continue
        pid = int(m.group(1))
        with open(fpath, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
        items = parse_items_from_text(content)
        total_pts = sum(v[0] for v in items.values())
        results[pid] = {
            "paper_id": pid,
            "filename": fname,
            "items": items,
            "total_pts": total_pts,
            "max_pts": 16.0,
            "score_10": round((total_pts / 16.0) * 10, 2),
            "percentage": round((total_pts / 16.0) * 100, 2)
        }
    return results

def process_single_file(file_path: str) -> Dict[int, Dict]:
    """Procesa un archivo consolidado que contiene los 20 papers."""
    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        content = f.read()

    chunks = re.split(r'(?=# Paper\s+\d+:)', content)
    results = {}
    for chunk in chunks:
        header_m = re.match(r'# Paper\s+(\d+):', chunk)
        if not header_m:
            continue
        pid = int(header_m.group(1))
        items = parse_items_from_text(chunk)
        total_pts = sum(v[0] for v in items.values())
        results[pid] = {
            "paper_id": pid,
            "items": items,
            "total_pts": total_pts,
            "max_pts": 16.0,
            "score_10": round((total_pts / 16.0) * 10, 2),
            "percentage": round((total_pts / 16.0) * 100, 2)
        }
    return results

def evaluate_all_models():
    """Ejecuta la auditoría para todos los modelos y muestra los resultados detallados."""
    all_models_data = {}
    print("=" * 80)
    print("AUDITORÍA DE PUNTUACIONES: EVALUACIÓN DE PAPERS (16 ÍTEMS)")
    print("=" * 80)

    for cfg in MODELS_CONFIG:
        mname = cfg["name"]
        print(f"\n>>> Modelo: {mname}")
        if cfg["type"] == "folder":
            data = process_folder(cfg["path"])
        else:
            data = process_single_file(cfg["path"])

        all_models_data[mname] = data

        scores_10 = []
        percentages = []
        for pid in sorted(data.keys()):
            pinfo = data[pid]
            pts = pinfo["total_pts"]
            s10 = pinfo["score_10"]
            pct = pinfo["percentage"]
            scores_10.append(s10)
            percentages.append(pct)
            print(f"  Paper {pid:2d}: {pts:4.1f}/16 pts -> {s10:5.2f}/10 ({pct:5.1f}%)")

        mean_10 = sum(scores_10) / len(scores_10) if scores_10 else 0
        mean_pct = sum(percentages) / len(percentages) if percentages else 0
        print(f"  --------------------------------------------------")
        print(f"  TOTAL PAPERS: {len(scores_10)} | NOTA MEDIA: {mean_10:.2f}/10 ({mean_pct:.1f}%)")

    return all_models_data

if __name__ == "__main__":
    evaluate_all_models()

