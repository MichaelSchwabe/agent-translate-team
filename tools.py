"""
tools.py – Agno-Tools für das Datenstrategie-Übersetzungssystem
===============================================================

Aufbau pro Tool:
  _fn_xyz(...)  →  reine Python-Funktion, direkt aufrufbar
  xyz(...)      →  @tool-dekorierte Variante für Agno-Agenten

So kann agents.py die Logik direkt aufrufen (_fn_...) ohne
auf __wrapped__ angewiesen zu sein, das Agno nicht setzt.
"""

import json
import re
import os
import requests

from agno.tools import tool
import config


# ──────────────────────────────────────────────
#  Dokument laden & chunken
# ──────────────────────────────────────────────
def _fn_load_and_chunk_document(filepath: str, chunk_size: int = config.CHUNK_SIZE) -> dict:
    """
    Reine Python-Funktion: lädt, bereinigt und teilt das Dokument.
    Gibt ein Dict zurück: {"total_chars": int, "total_chunks": int, "chunks": [str]}
    """
    with open(filepath, "r", encoding="utf-8", errors="replace") as f:
        raw = f.read()

    # Bereinigen
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", raw)
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = re.sub(r"^\d+\r?\n", "", text, flags=re.MULTILINE)
    text = text.strip()

    # Chunking an Absatzgrenzen
    paragraphs  = text.split("\n\n")
    chunks      = []
    current     = []
    current_len = 0

    for para in paragraphs:
        para_len = len(para) + 2
        if current_len + para_len > chunk_size and current:
            chunks.append("\n\n".join(current))
            current     = [para]
            current_len = para_len
        else:
            current.append(para)
            current_len += para_len

    if current:
        chunks.append("\n\n".join(current))

    return {"total_chars": len(text), "total_chunks": len(chunks), "chunks": chunks}


@tool
def load_and_chunk_document(filepath: str, chunk_size: int = config.CHUNK_SIZE) -> str:
    """
    Lädt eine Textdatei, bereinigt den Inhalt und teilt ihn in Chunks auf.

    Args:
        filepath:   Pfad zur Quelldatei
        chunk_size: Maximale Zeichen pro Chunk

    Returns:
        JSON-String mit {"total_chars": int, "total_chunks": int, "chunks": [str, ...]}
    """
    result = _fn_load_and_chunk_document(filepath, chunk_size)
    return json.dumps(result, ensure_ascii=False)


# ──────────────────────────────────────────────
#  Übersetzung speichern
# ──────────────────────────────────────────────
def _fn_save_translation(language_code: str, display_name: str, content: str) -> str:
    """
    Reine Python-Funktion: speichert den übersetzten Text als .txt-Datei.
    Gibt den Dateipfad zurück.
    """
    os.makedirs(config.OUTPUT_DIR, exist_ok=True)
    output_path = os.path.join(config.OUTPUT_DIR, f"datenstrategie_{language_code}.txt")

    header = (
        f"DATENSTRATEGIE DER BUNDESREGIERUNG – {display_name.upper()}\n"
        f"Modell: {config.MODEL_ID}\n"
        f"{'─' * 60}\n\n"
    )

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(header + content)

    return output_path


@tool
def save_translation(language_code: str, display_name: str, content: str) -> str:
    """
    Speichert eine fertige Übersetzung als .txt-Datei im Ausgabe-Verzeichnis.

    Args:
        language_code: ISO-Sprachcode (z.B. 'en', 'fr')
        display_name:  Anzeigename der Sprache (z.B. 'English')
        content:       Der übersetzte Text

    Returns:
        Pfad der gespeicherten Datei
    """
    return _fn_save_translation(language_code, display_name, content)


# ──────────────────────────────────────────────
#  LM-Studio Modelle auflisten
# ──────────────────────────────────────────────
def _fn_list_lmstudio_models() -> str:
    """Reine Python-Funktion: fragt LM-Studio nach geladenen Modellen."""
    try:
        resp = requests.get(f"{config.LM_STUDIO_BASE_URL}/models", timeout=5)
        resp.raise_for_status()
        models = [m["id"] for m in resp.json().get("data", [])]
        return ", ".join(models) if models else "Keine Modelle geladen"
    except Exception as e:
        return f"Fehler: {e}"


@tool
def list_lmstudio_models() -> str:
    """
    Gibt alle aktuell in LM-Studio geladenen Modelle zurück.

    Returns:
        Kommaseparierte Liste der Modell-IDs
    """
    return _fn_list_lmstudio_models()
