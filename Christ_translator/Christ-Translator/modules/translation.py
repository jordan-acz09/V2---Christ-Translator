from googletrans import Translator
from config import SUPPORTED_LANGUAGES
from modules.utils import (
    print_progress,
    save_text_to_file,
    handle_processing_error,
    get_logger,
    validate_language_code,
    generate_output_filename
)

# Set up logger for this module
logger = get_logger(__name__)

def translate_text(text, target_language):
    """Translate text to target language using Google Translate."""
    try:
        print_progress(f"Translating text to {target_language}", "PROCESSING")
        
        translator = Translator()
        result = translator.translate(text, dest=target_language)
        
        translated_text = result.text
        
        print_progress(f"Translation completed. Length: {len(translated_text)} characters", "SUCCESS")
        print(f"Translation preview: {translated_text[:100]}...")
        
        return translated_text
        
    except Exception as e:
        handle_processing_error(e, "translation", logger)
        return None

def translate_and_save(text, target_language):
    """Translate text and save to file."""
    if not text:
        print_progress("No text provided for translation", "ERROR")
        return None
    
    # Validate target language
    if not validate_language_code(target_language, SUPPORTED_LANGUAGES):
        print_progress(f"Unsupported language: {target_language}", "ERROR")
        return None
    
    # Perform translation
    translated_text = translate_text(text, target_language)
    
    if translated_text:
        # Generate output filename and save
        output_filename = generate_output_filename(f"translation_{target_language}", ".txt")
        output_filepath = save_text_to_file(translated_text, output_filename, "outputs")
        
        print_progress(f"Translation saved to {output_filepath}", "SUCCESS")
        return output_filepath
    
    return None

# Example usage (you can remove this if you're calling from main.py)
if __name__ == "__main__":
    target = input("What language do you want to convert to? ").strip().lower()
    
    if validate_language_code(target, SUPPORTED_LANGUAGES):
        # This would need to be integrated with your transcription output
        # For now, just showing the structure
        print_progress("Language validated successfully", "SUCCESS")
    else:
        print_progress(f"Sorry, language '{target}' is not available", "ERROR")
