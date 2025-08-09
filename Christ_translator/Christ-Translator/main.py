#!/usr/bin/env python3
"""
Christ-Translator Main Pipeline
A complete audio-to-text translation system for sermons and religious content.
"""

import argparse
import sys
import os
from pathlib import Path
from modules.utils import (
    setup_logging, 
    print_progress, 
    create_pipeline_status, 
    update_pipeline_status, 
    print_pipeline_summary,
    validate_audio_file_path,
    validate_language_code,
    get_logger
)
from modules.preprocessing import check_file
from modules.transcription import transcribe_file
from modules.translation import translate_and_save
from modules.summarizer import summarize_and_save
from config import SUPPORTED_LANGUAGES, ALLOWED_EXGTENSION

# Set up logging
setup_logging()
logger = get_logger(__name__)

def run_full_pipeline(audio_file, target_language, include_summary=False):
    """
    Run the complete translation pipeline.
    
    Args:
        audio_file (str): Path to audio file
        target_language (str): Target language code
        include_summary (bool): Whether to include summarization
    
    Returns:
        dict: Pipeline status and results
    """
    status = create_pipeline_status()
    
    try:
        # Step 1: Preprocessing
        print_progress("Starting Christ-Translator pipeline", "INFO")
        update_pipeline_status(status, "preprocessing")
        
        processed_file = check_file(audio_file)
        if not processed_file:
            update_pipeline_status(status, "preprocessing", success=False, 
                                error="Failed to process audio file")
            return status
        
        # Step 2: Transcription
        update_pipeline_status(status, "transcription")
        transcript = transcribe_file(processed_file)
        if not transcript:
            update_pipeline_status(status, "transcription", success=False, 
                                error="Failed to transcribe audio")
            return status
        
        # Step 3: Translation
        update_pipeline_status(status, "translation")
        translation_file = translate_and_save(transcript, target_language)
        if not translation_file:
            update_pipeline_status(status, "translation", success=False, 
                                error="Failed to translate text")
            return status
        
        # Step 4: Summarization (optional)
        if include_summary:
            update_pipeline_status(status, "summarization")
            summary_file = summarize_and_save(transcript)
            if summary_file:
                update_pipeline_status(status, "summarization", output_file=summary_file)
        
        print_progress("Pipeline completed successfully!", "SUCCESS")
        return status
        
    except Exception as e:
        logger.error(f"Pipeline failed: {e}")
        print_progress(f"Pipeline failed: {e}", "ERROR")
        return status

def run_transcription_only(audio_file):
    """
    Run only the transcription step.
    
    Args:
        audio_file (str): Path to audio file
    
    Returns:
        str: Transcribed text or None
    """
    try:
        print_progress("Running transcription only", "INFO")
        
        # Preprocessing
        processed_file = check_file(audio_file)
        if not processed_file:
            return None
        
        # Transcription
        transcript = transcribe_file(processed_file)
        return transcript
        
    except Exception as e:
        logger.error(f"Transcription failed: {e}")
        print_progress(f"Transcription failed: {e}", "ERROR")
        return None

def interactive_mode():
    """Run the pipeline in interactive mode."""
    print("\n" + "="*50)
    print("🎵 CHRIST-TRANSLATOR")
    print("="*50)
    
    # Get audio file
    while True:
        audio_file = input("\n📁 Enter path to audio file: ").strip()
        if validate_audio_file_path(audio_file):
            break
        print_progress("File not found. Please try again.", "ERROR")
    
    # Get target language
    print(f"\n🌍 Available languages: {', '.join(SUPPORTED_LANGUAGES[:10])}...")
    while True:
        target_lang = input("🌍 Enter target language code (e.g., 'es' for Spanish): ").strip().lower()
        if validate_language_code(target_lang, SUPPORTED_LANGUAGES):
            break
        print_progress(f"Language '{target_lang}' not supported. Please try again.", "ERROR")
    
    # Ask for summarization
    include_summary = input("\n📝 Include summary? (y/n): ").strip().lower() == 'y'
    
    # Run pipeline
    status = run_full_pipeline(audio_file, target_lang, include_summary)
    print_pipeline_summary(status)

def command_line_mode():
    """Run the pipeline with command line arguments."""
    parser = argparse.ArgumentParser(
        description="Christ-Translator: Audio to Text Translation Pipeline",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py audio.mp3 es                    # Full pipeline
  python main.py audio.mp3 es --summary          # With summarization
  python main.py audio.mp3 --transcribe-only     # Just transcription
        """
    )
    
    parser.add_argument("audio_file", help="Path to audio file")
    parser.add_argument("target_language", nargs="?", help="Target language code")
    parser.add_argument("--summary", action="store_true", help="Include summarization")
    parser.add_argument("--transcribe-only", action="store_true", help="Only transcribe, don't translate")
    
    args = parser.parse_args()
    
    # Validate audio file
    if not validate_audio_file_path(args.audio_file):
        print_progress(f"Audio file not found: {args.audio_file}", "ERROR")
        sys.exit(1)
    
    if args.transcribe_only:
        # Transcription only
        transcript = run_transcription_only(args.audio_file)
        if transcript:
            print_progress("Transcription completed successfully!", "SUCCESS")
        else:
            print_progress("Transcription failed", "ERROR")
            sys.exit(1)
    else:
        # Full pipeline
        if not args.target_language:
            print_progress("Target language required for full pipeline", "ERROR")
            sys.exit(1)
        
        if not validate_language_code(args.target_language, SUPPORTED_LANGUAGES):
            print_progress(f"Unsupported language: {args.target_language}", "ERROR")
            sys.exit(1)
        
        status = run_full_pipeline(args.audio_file, args.target_language, args.summary)
        print_pipeline_summary(status)

def main():
    """Main entry point."""
    try:
        if len(sys.argv) > 1:
            # Command line mode
            command_line_mode()
        else:
            # Interactive mode
            interactive_mode()
            
    except KeyboardInterrupt:
        print_progress("\nPipeline interrupted by user", "WARNING")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        print_progress(f"Unexpected error: {e}", "ERROR")
        sys.exit(1)

if __name__ == "__main__":
    main()
