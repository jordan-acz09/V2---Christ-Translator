#!/usr/bin/env python3
"""
Test script for Christ-Translator pipeline
"""

def test_imports():
    """Test that all modules can be imported."""
    print("🧪 Testing module imports...")
    
    try:
        from modules.preprocessing import check_file
        print("✅ Preprocessing module imported")
        
        from modules.transcription import transcribe_file
        print("✅ Transcription module imported")
        
        from modules.translation import translate_text
        print("✅ Translation module imported")
        
        from modules.summarizer import summarize_text
        print("✅ Summarizer module imported")
        
        from modules.utils import print_progress
        print("✅ Utils module imported")
        
        from config import SUPPORTED_LANGUAGES
        print("✅ Config module imported")
        
        print("\n🎉 All modules imported successfully!")
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False

def test_summarizer():
    """Test summarizer with sample text."""
    print("\n🧪 Testing summarizer...")
    
    try:
        from modules.summarizer import summarize_text
        
        sample_text = """
        This is a sample sermon text for testing the summarizer. 
        The summarizer should extract the most important sentences from this text.
        It uses extractive summarization to identify key points.
        This helps create concise summaries of longer religious content.
        """
        
        summary = summarize_text(sample_text)
        if summary:
            print(f"✅ Summarizer test passed. Summary: {summary[:50]}...")
            return True
        else:
            print("❌ Summarizer test failed")
            return False
            
    except Exception as e:
        print(f"❌ Summarizer test error: {e}")
        return False

def main():
    """Run all tests."""
    print("🚀 Christ-Translator Pipeline Tests")
    print("=" * 40)
    
    # Test imports
    imports_ok = test_imports()
    
    # Test summarizer
    summarizer_ok = test_summarizer()
    
    print("\n" + "=" * 40)
    if imports_ok and summarizer_ok:
        print("🎉 All tests passed! Pipeline is ready to use.")
        print("\nUsage examples:")
        print("  python main.py                    # Interactive mode")
        print("  python main.py audio.mp3 es       # Command line mode")
        print("  python main.py audio.mp3 es --summary  # With summarization")
    else:
        print("❌ Some tests failed. Please check the errors above.")
    
    print("=" * 40)

if __name__ == "__main__":
    main()
