# 📄 Datenstrategie Übersetzer – Agno Agent Team

Übersetzt die Datenstrategie der Bundesregierung in mehrere Sprachen –
neu gebaut mit dem **[Agno Framework](https://docs.agno.com)** und einem
lokalen LLM über **LM-Studio**.

---

## 🆚 Agno vs. eigenes Framework (Vorversion)

| Feature                  | Vorversion (reines Python) | Agno                                  |
|--------------------------|----------------------------|---------------------------------------|
| Agent-Klassen            | Manuell geschrieben        | `Agent(...)` – 1 Zeile                |
| LM-Studio-Integration    | Eigener `requests`-Code    | `LMStudio(id=...)` – nativ            |
| Tools                    | Methoden in Klassen        | `@tool` Decorator auf Funktionen      |
| Team-Koordination        | `ThreadPoolExecutor`       | `Agent(team=[...])` – eingebaut       |
| Streaming                | Manuell implementieren     | `stream=True` – out of the box        |
| Interaktiver Modus       | Nicht vorhanden            | `agent.print_response(stream=True)`   |
| Monitoring               | Manuelles Logging          | Agno Playground / AgentOS             |

---

## 🏗️ Architektur

```
┌─────────────────────────────────────────────────────────┐
│               OrchestratorAgent  (Agno Team-Leader)     │
│                                                         │
│   Tools:                                                │
│   ├── load_and_chunk_document()  – lädt & teilt PDF     │
│   └── list_lmstudio_models()     – zeigt Modelle        │
│                                                         │
│   Team:                                                 │
│   ├── TranslationAgent-EN  (English)                    │
│   ├── TranslationAgent-FR  (Français)                   │
│   ├── TranslationAgent-ES  (Español)                    │
│   └── TranslationAgent-PL  (Polski)                     │
└─────────────────────────────────────────────────────────┘

Jeder TranslationAgent:
  - eigenes LMStudio-Modell-Objekt
  - Tool: save_translation()  – speichert Ergebnis
  - System-Prompt: spezialisiert auf Zielsprache
```

**Dateien:**

| Datei          | Beschreibung                                  |
|----------------|-----------------------------------------------|
| `config.py`    | Zentrale Einstellungen                        |
| `tools.py`     | Agno-`@tool` Funktionen (Laden, Speichern)    |
| `agents.py`    | Agent-Definitionen & Workflow-Orchestrierung  |
| `main.py`      | CLI mit mehreren Betriebsmodi                 |
| `requirements.txt` | Python-Abhängigkeiten                     |

---

## ⚙️ Installation

```bash
# Virtuelles Environment erstellen (empfohlen)
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate

# Abhängigkeiten installieren
pip install -r requirements.txt
```

---

## 🚀 Schnellstart

### 1. LM-Studio vorbereiten
1. LM-Studio öffnen
2. Ein Modell laden (z.B. `Llama-3-8B-Instruct`, `Mistral-7B-Instruct`)
3. **"Local Server"** → **"Start Server"** klicken

### 2. Modell-ID eintragen
```bash
# Welche Modelle sind geladen?
python main.py --list-models

# In config.py anpassen:
MODEL_ID = "lmstudio-community/Meta-Llama-3-8B-Instruct-GGUF"
```

### 3. Verbindung testen
```bash
python main.py --check
```

### 4. Übersetzen
```bash
# Alle Sprachen (EN, FR, ES, PL)
python main.py

# Nur Englisch und Französisch
python main.py --languages en fr

# Interaktiver Chat-Modus mit dem Orchestrator
python main.py --interactive
```

---

## 💬 Interaktiver Modus

```
python main.py --interactive

Du: Lade das Dokument und sag mir wie viele Seiten es hat
Orchestrator: [ruft load_and_chunk_document auf] ...

Du: Übersetze nur die ersten 3 Chunks ins Englische
Orchestrator: [delegiert an TranslationAgent-EN] ...
```

---

## 📋 Alle CLI-Optionen

```
python main.py [Optionen]

  --languages, -l  CODE [...]   Sprachcodes (en fr es pl)
  --source,    -s  PFAD         Quelldatei
  --output,    -o  PFAD         Ausgabeverzeichnis (Standard: translations/)
  --workers,   -w  ZAHL         Parallele Agenten (Standard: 2)
  --check,     -c               LM-Studio Verbindung testen
  --list-models                 Geladene Modelle anzeigen
  --interactive, -i             Chat-Modus mit dem Orchestrator
```

---

## 🌍 Weitere Sprachen hinzufügen

`config.py` editieren:

```python
TARGET_LANGUAGES = [
    ("en", "English",  "English"),
    ("fr", "Français", "French"),
    ("zh", "中文",      "Chinese"),   # ← neu
    ("ja", "日本語",    "Japanese"),  # ← neu
]
```

---

## 📂 Ausgabe

```
translations/
├── datenstrategie_en.txt
├── datenstrategie_fr.txt
├── datenstrategie_es.txt
└── datenstrategie_pl.txt
```
