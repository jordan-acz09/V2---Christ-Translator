import os
import pydub
from datetime import datetime
from modules.utils import (
    print_progress, 
    save_text_to_file, 
    handle_processing_error, 
    get_logger,
    clean_text,
    generate_output_filename
)
from config import WHISPER_MODEL_SIZE

# Set up logger for this module
logger = get_logger(__name__)

# Lazy-load Whisper model using configured size
_model = None

def get_whisper_model():
    global _model
    if _model is None:
        try:
            size = WHISPER_MODEL_SIZE
        except Exception:
            size = "small"
        try:
            try:
                import whisper  # local model path
            except ImportError as e:
                raise RuntimeError(
                    "Local Whisper not available. Enable API by setting USE_OPENAI_WHISPER_API=true "
                    "and set OPENAI_API_KEY, or free disk space and install openai-whisper."
                ) from e
            _model = whisper.load_model(size)
        except AttributeError as e:
            # Common cause: wrong package installed ('whisper' instead of 'openai-whisper')
            raise RuntimeError(
                "Incorrect 'whisper' package detected. Uninstall 'whisper' and install 'openai-whisper'. "
                "Commands: pip uninstall -y whisper && pip install openai-whisper"
            ) from e
    return _model

# API-based transcription fallback (no heavy local dependencies)
def transcribe_with_openai_api(audio_path):
    """Transcribe using OpenAI Whisper API to avoid local installation size."""
    # Lazy import to keep this optional
    try:
        from openai import OpenAI
    except Exception as e:
        raise RuntimeError("OpenAI SDK not installed. Install with: pip install openai") from e

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY environment variable not set.")

    client = OpenAI(api_key=api_key)
    try:
        with open(audio_path, "rb") as f:
            resp = client.audio.transcriptions.create(
                model="whisper-1",
                file=f
            )
        # New SDK returns object with .text
        text = getattr(resp, "text", None)
        if not text:
            # Fallback if dict-like
            text = resp.get("text") if isinstance(resp, dict) else None
        if not text:
            raise RuntimeError("No transcription text received from OpenAI API")
        return text
    except Exception:
        # Let caller handle detailed error reporting
        raise

def convert_to_mono_wav(input_path, output_path):
    from pydub import AudioSegment
    audio = AudioSegment.from_file(input_path)
    audio = audio.set_channels(1).set_frame_rate(16000)  # mono, 16kHz sample rate
    audio.export(output_path, format="wav")

def transcribe_with_vosk(audio_path):
    """Transcribe audio file to text using Vosk, with automatic audio conversion."""
    try:
        from vosk import Model, KaldiRecognizer
        import wave
        import json
        import tempfile
        import os
    except ImportError as e:
        raise RuntimeError("Vosk not installed. Install with: pip install vosk") from e

    model_path = "vosk-model-small-en-us-0.15"  # Set your Vosk model path here
    if not os.path.exists(model_path):
        raise RuntimeError(f"Vosk model not found at {model_path}. Please download and unzip it.")

    # Convert input audio to WAV mono PCM 16kHz if needed, using a temp file
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=True) as temp_wav_file:
        try:
            with wave.open(audio_path, "rb") as wf:
                # Check if audio is already in correct format
                if wf.getnchannels() == 1 and wf.getsampwidth() == 2 and wf.getframerate() == 16000 and wf.getcomptype() == "NONE":
                    wav_path_to_use = audio_path
                else:
                    # Convert audio
                    convert_to_mono_wav(audio_path, temp_wav_file.name)
                    wav_path_to_use = temp_wav_file.name
        except wave.Error:
            # Probably not a WAV file, convert anyway
            convert_to_mono_wav(audio_path, temp_wav_file.name)
            wav_path_to_use = temp_wav_file.name

        # Open the (possibly converted) WAV for transcription
        wf = wave.open(wav_path_to_use, "rb")
        model = Model(model_path)
        rec = KaldiRecognizer(model, wf.getframerate())

        result_text = []
        while True:
            data = wf.readframes(4000)
            if len(data) == 0:
                break
            if rec.AcceptWaveform(data):
                res = json.loads(rec.Result())
                result_text.append(res.get('text', ''))

        final_res = json.loads(rec.FinalResult())
        result_text.append(final_res.get('text', ''))

        transcript = " ".join(result_text).strip()
        return transcript

def transcribe_file(audio_path):
    """Transcribe audio file to text using OpenAI API, then Vosk, then local Whisper."""
    try:
        use_api = os.getenv("USE_OPENAI_WHISPER_API", "false").lower() == "true"
        use_vosk = os.getenv("USE_VOSK", "false").lower() == "true"

        transcript = None

        if use_api:
            try:
                print_progress(f"Trying OpenAI Whisper API for {audio_path}", "PROCESSING")
                transcript = transcribe_with_openai_api(audio_path)
            except Exception as e:
                print_progress(f"OpenAI API failed: {e}.", "WARNING")

        if transcript is None and use_vosk:
            try:
                print_progress(f"Trying Vosk for {audio_path}", "PROCESSING")
                transcript = transcribe_with_vosk(audio_path)
            except Exception as e:
                print_progress(f"Vosk transcription failed: {e}.", "WARNING")

        if transcript is None:
            print_progress(f"Using local Whisper model for {audio_path}", "PROCESSING")
            model = get_whisper_model()
            result = model.transcribe(audio_path)
            transcript = result["text"]

        transcript = clean_text(transcript)
        print_progress(f"Transcription completed. Length: {len(transcript)} characters", "SUCCESS")
        print(f"Transcript preview: {transcript[:100]}...")

        output_filename = generate_output_filename("transcription", ".txt")
        output_filepath = save_text_to_file(transcript, output_filename, "outputs")

        print_progress(f"Transcript saved to {output_filepath}", "SUCCESS")

        return transcript

    except Exception as e:
        handle_processing_error(e, "transcription", logger)
        return None
