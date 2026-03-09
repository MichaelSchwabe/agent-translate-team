#!/usr/bin/env python3
"""
main.py – Einstiegspunkt für das Agno Datenstrategie-Übersetzer Team
=====================================================================

Verwendung:
    python main.py                        # alle Sprachen übersetzen
    python main.py --languages en fr      # nur Englisch + Französisch
    python main.py --check                # LM-Studio Verbindung testen
    python main.py --list-models          # geladene Modelle anzeigen
    python main.py --interactive          # Orchestrator im Chat-Modus
"""

import argparse
import sys
import requests

import config
from agents import run_translation_team, create_orchestrator, create_translation_agent
from tools import list_lmstudio_models


# ──────────────────────────────────────────────
#  Verbindungstest
# ──────────────────────────────────────────────
def check_connection() -> bool:
    url = f"{config.LM_STUDIO_BASE_URL}/models"
    print(f"Verbindung testen: {url}")
    try:
        resp = requests.get(url, timeout=5)
        resp.raise_for_status()
        models = resp.json().get("data", [])
        print(f"✅ LM-Studio erreichbar! {len(models)} Modell(e) geladen:")
        for m in models:
            print(f"   → {m['id']}")
        return True
    except requests.exceptions.ConnectionError:
        print(f"❌ Keine Verbindung zu {config.LM_STUDIO_BASE_URL}")
        print("   Stelle sicher, dass LM-Studio läuft und der Server gestartet ist.")
        return False
    except Exception as e:
        print(f"❌ Fehler: {e}")
        return False


# ──────────────────────────────────────────────
#  Interaktiver Modus
# ──────────────────────────────────────────────
def interactive_mode():
    """
    Startet den Orchestrator im interaktiven Chat-Modus.
    Nützlich zum Debuggen oder für manuelle Steuerung.
    """
    from agno.agent import Agent
    from agents import create_orchestrator, create_translation_agent

    print("\n🤖 Interaktiver Agno Orchestrator-Modus")
    print("   (Eingabe 'exit' zum Beenden)\n")

    # Alle Übersetzungs-Agenten erstellen
    translation_agents = [
        create_translation_agent(code, display, prompt)
        for code, display, prompt in config.TARGET_LANGUAGES
    ]
    orchestrator = create_orchestrator(translation_agents)

    while True:
        try:
            user_input = input("Du: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nAuf Wiedersehen!")
            break

        if user_input.lower() in ("exit", "quit", "bye"):
            print("Auf Wiedersehen!")
            break

        if not user_input:
            continue

        print("\nOrchestrator: ", end="", flush=True)
        orchestrator.print_response(user_input, stream=True)
        print()


# ──────────────────────────────────────────────
#  CLI
# ──────────────────────────────────────────────
def parse_args():
    parser = argparse.ArgumentParser(
        description="Datenstrategie Übersetzer – Agno Agent Team",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument(
        "--languages", "-l",
        nargs="+",
        metavar="CODE",
        help="Sprachcodes, z.B.: en fr es pl",
    )
    parser.add_argument(
        "--source", "-s",
        default=config.SOURCE_FILE,
        help=f"Pfad zur Quelldatei (Standard: {config.SOURCE_FILE})",
    )
    parser.add_argument(
        "--output", "-o",
        default=config.OUTPUT_DIR,
        help=f"Ausgabe-Verzeichnis (Standard: {config.OUTPUT_DIR})",
    )
    parser.add_argument(
        "--workers", "-w",
        type=int,
        default=2,
        help="Parallele Übersetzungs-Agenten (Standard: 2)",
    )
    parser.add_argument(
        "--check", "-c",
        action="store_true",
        help="LM-Studio Verbindung testen",
    )
    parser.add_argument(
        "--list-models",
        action="store_true",
        help="Verfügbare LM-Studio Modelle anzeigen",
    )
    parser.add_argument(
        "--interactive", "-i",
        action="store_true",
        help="Orchestrator im interaktiven Chat-Modus starten",
    )
    return parser.parse_args()


def main():
    args = parse_args()

    # Diagnose-Modi
    if args.check:
        sys.exit(0 if check_connection() else 1)

    if args.list_models:
        from tools import _fn_list_lmstudio_models
        print(_fn_list_lmstudio_models())
        sys.exit(0)

    if args.interactive:
        interactive_mode()
        sys.exit(0)

    # Verbindung prüfen
    print("=" * 55)
    print("  Datenstrategie Übersetzer – Agno Agent Team")
    print("=" * 55)
    if not check_connection():
        print("\nAbbruch: LM-Studio nicht erreichbar.")
        sys.exit(1)

    # Ziel-Sprachen filtern
    languages = config.TARGET_LANGUAGES
    if args.languages:
        requested = set(args.languages)
        languages = [l for l in languages if l[0] in requested]
        if not languages:
            valid = [l[0] for l in config.TARGET_LANGUAGES]
            print(f"Ungültige Sprachcodes. Verfügbar: {valid}")
            sys.exit(1)

    # Output-Verzeichnis überschreiben falls angegeben
    config.OUTPUT_DIR = args.output

    print(f"\nModell:        {config.MODEL_ID}")
    print(f"Sprachen:      {[l[1] for l in languages]}")
    print(f"Quelle:        {args.source}")
    print(f"Ausgabe:       {args.output}/")
    print(f"Workers:       {args.workers}\n")

    # Agent-Team starten
    run_translation_team(
        source_file=args.source,
        target_languages=languages,
        max_workers=args.workers,
    )


if __name__ == "__main__":
    main()
