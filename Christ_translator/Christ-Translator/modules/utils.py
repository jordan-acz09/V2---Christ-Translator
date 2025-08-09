import os
import logging
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, Any

# Set up logging
def setup_logging(log_level: str = "INFO") -> None:
    """Set up logging configuration for the application."""
    logging.basicConfig(
        level=getattr(logging, log_level.upper()),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('christ_translator.log'),
            logging.StreamHandler()
        ]
    )

def get_logger(name: str) -> logging.Logger:
    """Get a logger instance for a specific module."""
    return logging.getLogger(name)

# File handling utilities
def ensure_directory_exists(directory: str) -> None:
    """Create directory if it doesn't exist."""
    Path(directory).mkdir(parents=True, exist_ok=True)

def get_file_extension(filename: str) -> str:
    """Get file extension in lowercase."""
    return Path(filename).suffix.lower()

def is_valid_audio_file(filename: str, allowed_extensions: list) -> bool:
    """Check if file is a valid audio file."""
    ext = get_file_extension(filename)
    return ext in allowed_extensions

def generate_output_filename(prefix: str, extension: str = ".txt") -> str:
    """Generate a timestamped output filename."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"{prefix}_{timestamp}{extension}"

def save_text_to_file(text: str, filename: str, output_dir: str = "outputs") -> str:
    """Save text content to a file."""
    ensure_directory_exists(output_dir)
    filepath = os.path.join(output_dir, filename)
    
    try:
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(text)
        return filepath
    except Exception as e:
        logging.error(f"Failed to save file {filepath}: {e}")
        raise

# Input validation utilities
def validate_language_code(language_code: str, supported_languages: list) -> bool:
    """Validate if a language code is supported."""
    return language_code.lower() in [lang.lower() for lang in supported_languages]

def validate_audio_file_path(file_path: str) -> bool:
    """Validate if audio file exists and is accessible."""
    return os.path.exists(file_path) and os.path.isfile(file_path)

# Error handling utilities
def handle_processing_error(error: Exception, operation: str, logger: logging.Logger) -> None:
    """Standardized error handling for processing operations."""
    logger.error(f"Error during {operation}: {str(error)}")
    print(f"❌ Error during {operation}: {str(error)}")

def safe_operation(operation_func, *args, **kwargs):
    """Decorator for safe operation execution with error handling."""
    try:
        return operation_func(*args, **kwargs)
    except Exception as e:
        handle_processing_error(e, operation_func.__name__, logging.getLogger(__name__))
        return None

# Progress and status utilities
def print_progress(message: str, status: str = "INFO") -> None:
    """Print formatted progress messages."""
    timestamp = datetime.now().strftime("%H:%M:%S")
    status_icons = {
        "INFO": "ℹ️",
        "SUCCESS": "✅", 
        "ERROR": "❌",
        "WARNING": "⚠️",
        "PROCESSING": "🔄"
    }
    icon = status_icons.get(status, "ℹ️")
    print(f"{icon} [{timestamp}] {message}")

def format_duration(seconds: float) -> str:
    """Format duration in seconds to human readable format."""
    if seconds < 60:
        return f"{seconds:.1f}s"
    elif seconds < 3600:
        minutes = seconds / 60
        return f"{minutes:.1f}m"
    else:
        hours = seconds / 3600
        return f"{hours:.1f}h"

# Configuration utilities
def load_config_value(key: str, default: Any = None) -> Any:
    """Load configuration value with fallback to default."""
    try:
        import config
        return getattr(config, key, default)
    except ImportError:
        return default

# Text processing utilities
def clean_text(text: str) -> str:
    """Clean and normalize text content."""
    if not text:
        return ""
    
    # Remove extra whitespace
    text = " ".join(text.split())
    
    # Remove common audio transcription artifacts
    text = text.replace("[music]", "").replace("[silence]", "")
    
    return text.strip()

def truncate_text(text: str, max_length: int = 100) -> str:
    """Truncate text to specified length with ellipsis."""
    if len(text) <= max_length:
        return text
    return text[:max_length-3] + "..."

# Pipeline utilities
def create_pipeline_status() -> Dict[str, Any]:
    """Create a status dictionary for tracking pipeline progress."""
    return {
        "start_time": datetime.now(),
        "steps_completed": [],
        "current_step": None,
        "errors": [],
        "output_files": []
    }

def update_pipeline_status(status: Dict[str, Any], step: str, success: bool = True, 
                         error: Optional[str] = None, output_file: Optional[str] = None) -> None:
    """Update pipeline status with step completion."""
    status["current_step"] = step
    if success:
        status["steps_completed"].append(step)
        if output_file:
            status["output_files"].append(output_file)
    else:
        status["errors"].append({"step": step, "error": error})

def print_pipeline_summary(status: Dict[str, Any]) -> None:
    """Print a summary of the pipeline execution."""
    duration = datetime.now() - status["start_time"]
    
    print("\n" + "="*50)
    print("PIPELINE SUMMARY")
    print("="*50)
    print(f"Duration: {format_duration(duration.total_seconds())}")
    print(f"Steps completed: {len(status['steps_completed'])}")
    print(f"Output files: {len(status['output_files'])}")
    
    if status["errors"]:
        print(f"Errors: {len(status['errors'])}")
        for error in status["errors"]:
            print(f"  - {error['step']}: {error['error']}")
    
    print("="*50)
