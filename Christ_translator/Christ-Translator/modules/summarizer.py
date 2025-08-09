import nltk
import sumy
import spacy
import os
from pathlib import Path
from pydub import AudioSegment
from modules.utils import (
    print_progress,
    handle_processing_error,
    get_logger,
    save_text_to_file,
    generate_output_filename
)

# Set up logger for this module
logger = get_logger(__name__)

def summarize_text(text, max_length=200):
    """Summarize text using extractive summarization."""
    try:
        print_progress(f"Summarizing text", "PROCESSING")
        
        # FIXED: Added proper summarization logic using sumy
        from sumy.parsers.plaintext import PlaintextParser
        from sumy.nlp.tokenizers import Tokenizer
        from sumy.summarizers.lsa import LsaSummarizer
        
        # Parse the text for summarization
        parser = PlaintextParser.from_string(text, Tokenizer("english"))
        summarizer = LsaSummarizer()
        
        # Get summary sentences (extract 3 most important sentences)
        summary_sentences = summarizer(parser.document, 3)
        
        # Join sentences into summary text
        summary = " ".join([str(sentence) for sentence in summary_sentences])
        
        # Limit summary length
        if len(summary) > max_length:
            summary = summary[:max_length] + "..."
        
        print_progress(f"Summarization completed. Length: {len(summary)} characters", "SUCCESS")
        print(f"Summary preview: {summary[:100]}...")
        
        # FIXED: Added missing return statement
        return summary
        
    except Exception as e:
        handle_processing_error(e, "summarization", logger)
        return None

def extract_key_points(text):
    """Extract key points from text using NLP."""
    try:
        print_progress(f"Extracting key points", "PROCESSING")
        
        # FIXED: Added proper key point extraction using spacy
        import spacy
        nlp = spacy.load("en_core_web_sm")
        doc = nlp(text)
        
        # Extract noun phrases and named entities as key points
        key_points = []
        for chunk in doc.noun_chunks:
            key_points.append(chunk.text.strip())
        
        # Also extract named entities
        for ent in doc.ents:
            if ent.text.strip() not in key_points:
                key_points.append(ent.text.strip())
        
        # Limit to top 10 key points
        key_points = key_points[:10]
        
        # Join key points with bullet points
        bullet_points = "\n• " + "\n• ".join(key_points)
        
        print_progress(f"Key point extraction completed. Found {len(key_points)} key points", "SUCCESS")
        print(f"Key points preview: {bullet_points[:100]}...")
        
        # FIXED: Added missing return statement
        return bullet_points

    except Exception as e:
        handle_processing_error(e, "key point extraction", logger)
        return None

def create_bullet_summary(text):
    """Create a bullet summary from text."""
    try:
        print_progress(f"Creating bullet summary", "PROCESSING")
        
        # FIXED: Added proper bullet summary creation
        # First get the main summary
        summary = summarize_text(text, max_length=300)
        
        if summary:
            # Then extract key points
            key_points = extract_key_points(text)
            
            # Combine summary and key points
            bullet_summary = f"SUMMARY:\n{summary}\n\nKEY POINTS:{key_points}"
            
            print_progress(f"Bullet summary created. Length: {len(bullet_summary)} characters", "SUCCESS")
            print(f"Bullet summary preview: {bullet_summary[:100]}...")
            
            # FIXED: Added missing return statement
            return bullet_summary
        else:
            print_progress("Failed to create summary", "ERROR")
            return None

    except Exception as e:
        handle_processing_error(e, "bullet summary creation", logger)
        return None

def summarize_and_save(text, output_dir="outputs"):
    """Summarize text and save to file."""
    # FIXED: Completed the incomplete function
    if not text:
        print_progress("No text provided for summarization", "ERROR")
        return None 
    
    # Create summary
    summary = summarize_text(text)
    
    if summary:
        # Generate filename and save
        filename = generate_output_filename("summary", ".txt")
        filepath = save_text_to_file(summary, filename, output_dir)
        
        print_progress(f"Summary saved to {filepath}", "SUCCESS")
        return filepath
    else:
        print_progress("Failed to create summary", "ERROR")
        return None 
