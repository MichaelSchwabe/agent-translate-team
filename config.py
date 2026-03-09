# ============================================================
#  config.py – Zentrale Konfiguration
# ============================================================

# LM-Studio Modell-ID
# Tipp: python main.py --list-models  → zeigt alle geladenen Modelle
MODEL_ID = "qwen/qwen3-vl-30b"   # z.B. "lmstudio-community/Meta-Llama-3-8B-Instruct-GGUF"

# LM-Studio Server (Standard-Port)
LM_STUDIO_BASE_URL = "http://localhost:1234/v1"

# Generierungs-Parameter
TEMPERATURE = 0.3
MAX_TOKENS  = 2048

# Quelldokument
SOURCE_FILE = "data/2021-08-12-datenstrategie-deutsch-data.pdf"

# Ausgabe-Verzeichnis
OUTPUT_DIR = "translations"

# Ziel-Sprachen: (sprachcode, anzeigename, prompt_sprache)
TARGET_LANGUAGES = [
    ("en", "English",  "English"),
    ("fr", "Français", "French"),
    ("es", "Español",  "Spanish"),
    ("pl", "Polski",   "Polish"),
]

# Maximale Chunk-Größe in Zeichen
CHUNK_SIZE = 3000
