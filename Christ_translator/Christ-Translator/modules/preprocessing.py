import os 
from pathlib import Path
from pydub import AudioSegment
from modules.utils import (
    print_progress,
    handle_processing_error,
    get_logger,
    validate_audio_file_path,
    is_valid_audio_file
)

# Set up logger for this module
logger = get_logger(__name__)

def convert_to_wav(filename):
    """Convert audio file to WAV format with specific parameters."""
    try:
        print_progress(f"Converting {filename} to WAV format", "PROCESSING")
        
        audio = AudioSegment.from_file(filename)
        new_file = str(Path(filename).with_suffix(".wav"))
        
        # Set audio parameters
        audio = audio.set_channels(1)         # mono
        audio = audio.set_frame_rate(16000)   # 16kHz sample rate
        
        audio.export(new_file, format="wav")
        
        print_progress(f"Successfully converted to {new_file}", "SUCCESS")
        return new_file
        
    except Exception as e:
        handle_processing_error(e, "audio conversion", logger)
        return None

def check_file(input_file):
    """Check and prepare audio file for processing."""
    # Validate file exists
    if not validate_audio_file_path(input_file):
        print_progress(f"File not found: {input_file}", "ERROR")
        return None
    
    # Check if it's already in WAV format
    if is_valid_audio_file(input_file, [".wav"]):
        print_progress("Audio file is already in WAV format", "SUCCESS")
        return input_file
    else:
        print_progress("Audio file needs conversion to WAV format", "INFO")
        wav_file = convert_to_wav(input_file)
        
        if wav_file:   
            print_progress(f"File converted successfully: {wav_file}", "SUCCESS")
            return wav_file
        else:
            print_progress("Failed to convert audio file to WAV format", "ERROR")
            return None

