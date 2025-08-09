import os
import pycountry

UPLOAD_FOLDER = "uploads"
OUTPUT_FOLDER = "outputs"

ALLOWED_EXTENSIONS = ["wav", "mp3", "flac", "m4a"]

WHISPER_MODEL_SIZE = "small"

# Environment flags to enable/disable transcription methods
USE_OPENAI_WHISPER_API = os.getenv("USE_OPENAI_WHISPER_API", "false").lower() == "true"
USE_VOSK = os.getenv("USE_VOSK", "false").lower() == "true"

# Path to Vosk model directory (update this path where you download the model)
VOSK_MODEL_PATH = "vosk-model-small-en-us-0.15"

# Gather supported languages
supported_languages = set()
for lang in pycountry.languages:
    if hasattr(lang, 'alpha_2'):
        supported_languages.add(lang.alpha_2.lower())
    if hasattr(lang, 'alpha_3'):
        supported_languages.add(lang.alpha_3.lower())

SUPPORTED_LANGUAGES = sorted(supported_languages)
