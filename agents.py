"""
agents.py – Agent-Team mit dem Agno-Framework
==============================================

Architektur:
  ┌──────────────────────────────────────────────────┐
  │              OrchestratorAgent (Team-Leader)     │
  │  - Tools: load_and_chunk_document,               │
  │            list_lmstudio_models                  │
  │  - Koordiniert das Team per Delegation           │
  └────────────────────┬─────────────────────────────┘
                       │  delegiert an
       ┌───────────────┼───────────────┐
       ▼               ▼               ▼
  TranslationAgent  TranslationAgent  TranslationAgent
     (Englisch)      (Französisch)     (Spanisch) ...
       │
       └── Tool: save_translation
"""

import json
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

from agno.agent import Agent
from agno.models.lmstudio import LMStudio

import config
from tools import (
    load_and_chunk_document, save_translation, list_lmstudio_models,
    _fn_load_and_chunk_document, _fn_save_translation, _fn_list_lmstudio_models,
)


# ──────────────────────────────────────────────
#  Modell-Factory
# ──────────────────────────────────────────────
def make_model() -> LMStudio:
    """
    Erstellt eine LMStudio-Modellinstanz.
    Agno's nativer LMStudio-Connector zeigt direkt auf localhost:1234.
    """
    return LMStudio(
        id=config.MODEL_ID,
        temperature=config.TEMPERATURE,
        max_tokens=config.MAX_TOKENS,
    )


# ──────────────────────────────────────────────
#  Übersetzungs-Agent
# ──────────────────────────────────────────────
def create_translation_agent(
    language_code: str,
    display_name:  str,
    prompt_lang:   str,
) -> Agent:
    """
    Erstellt einen spezialisierten Übersetzungs-Agenten für eine Zielsprache.
    Der Agent erhält das Tool 'save_translation' zum Speichern der Ergebnisse.
    """
    return Agent(
        name=f"TranslationAgent-{language_code.upper()}",
        role=f"Expert translator for German → {display_name}",
        model=make_model(),
        tools=[save_translation],
        instructions=[
            f"You are a professional translator specializing in government policy documents.",
            f"Your task: translate German text faithfully and accurately into {prompt_lang}.",
            f"Rules:",
            f"- Preserve all structure, headings, numbering, and formatting exactly.",
            f"- Translate completely – do NOT summarize or skip any content.",
            f"- Keep technical terms precise and consistent throughout.",
            f"- Output ONLY the translated text, no preamble or explanation.",
        ],
        markdown=False,
    )


# ──────────────────────────────────────────────
#  Übersetzungs-Workflow (pro Sprache)
# ──────────────────────────────────────────────
def translate_document_to_language(
    chunks:        list[str],
    language_code: str,
    display_name:  str,
    prompt_lang:   str,
) -> str:
    """
    Übersetzt alle Chunks mit einem dedizierten Agenten und speichert das Ergebnis.

    Returns:
        Pfad der gespeicherten Übersetzungsdatei
    """
    agent       = create_translation_agent(language_code, display_name, prompt_lang)
    total       = len(chunks)
    translated  = []

    print(f"\n{'=' * 55}")
    print(f"  {agent.name} → {display_name} ({total} Chunks)")
    print(f"{'=' * 55}")

    for i, chunk in enumerate(chunks, start=1):
        print(f"  [{agent.name}] Chunk {i}/{total} …")
        prompt = (
            f"Translate this German government policy text to {prompt_lang}.\n\n"
            f"--- GERMAN TEXT ---\n{chunk}\n--- END ---"
        )
        response = agent.run(prompt)
        translated.append(response.content)

        # Kurze Pause zwischen Aufrufen
        if i < total:
            time.sleep(0.5)

    full_translation = "\n\n".join(translated)

    # Ergebnis direkt speichern via _fn_-Hilfsfunktion
    output_path = _fn_save_translation(language_code, display_name, full_translation)

    print(f"  [{agent.name}] ✅ Gespeichert → {output_path}")
    return output_path


# ──────────────────────────────────────────────
#  Orchestrator-Agent
# ──────────────────────────────────────────────
def create_orchestrator(translation_agents: list[Agent]) -> Agent:
    """
    Erstellt den Orchestrator als Agno-Team-Leader.
    Er hat Zugriff auf Lade- und Diagnose-Tools und koordiniert
    das Übersetzer-Team.
    """
    return Agent(
        name="OrchestratorAgent",
        role="Document processing coordinator and team manager",
        model=make_model(),
        team=translation_agents,
        tools=[load_and_chunk_document, list_lmstudio_models],
        instructions=[
            "You coordinate a team of translation agents.",
            "Your workflow:",
            "1. Use load_and_chunk_document to load and split the source document.",
            "2. Report the document statistics (total chars, total chunks).",
            "3. Delegate translation tasks to the appropriate team agents.",
            "4. Confirm completion of all translations.",
            "Always be concise and structured in your status reports.",
        ],
        markdown=True,
    )


# ──────────────────────────────────────────────
#  Haupt-Workflow
# ──────────────────────────────────────────────
def run_translation_team(
    source_file:      str,
    target_languages: list[tuple[str, str, str]],
    max_workers:      int = 2,
) -> dict[str, str]:
    """
    Startet das vollständige Agent-Team:
    1. Orchestrator lädt und analysiert das Dokument
    2. TranslationAgents übersetzen parallel in alle Zielsprachen
    3. Ergebnisse werden als .txt-Dateien gespeichert

    Args:
        source_file:      Pfad zur Quelldatei
        target_languages: [(code, anzeigename, prompt_sprache), ...]
        max_workers:      Parallele Übersetzungs-Threads

    Returns:
        { sprachcode: dateipfad }
    """
    # 1. Dokument laden und chunken (direkt via _fn_, kein LLM-Aufruf nötig)
    print("\n[Orchestrator] Dokument laden …")
    doc_data = _fn_load_and_chunk_document(source_file, config.CHUNK_SIZE)
    chunks   = doc_data["chunks"]

    print(f"[Orchestrator] ✅ {doc_data['total_chars']:,} Zeichen, "
          f"{doc_data['total_chunks']} Chunks geladen")

    # 2. Parallel übersetzen
    results = {}

    def translate_one(lang_tuple):
        code, display, prompt_lang = lang_tuple
        path = translate_document_to_language(chunks, code, display, prompt_lang)
        return code, path

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {
            executor.submit(translate_one, lang): lang[0]
            for lang in target_languages
        }
        for future in as_completed(futures):
            code, path = future.result()
            results[code] = path

    print(f"\n[Orchestrator] 🎉 Alle {len(results)} Übersetzungen abgeschlossen!")
    for code, path in results.items():
        print(f"  {code}: {path}")

    return results
