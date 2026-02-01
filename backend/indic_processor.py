from typing import Optional
from utils.text_utils import detect_language_script
from utils.logger import logger

class IndicProcessor:
    """
    Process Indic language text
    Provides language detection, normalization, and basic transliteration
    """
    
    def __init__(self):
        self.supported_languages = [
            'hi',  # Hindi
            'bn',  # Bengali
            'te',  # Telugu
            'mr',  # Marathi
            'ta',  # Tamil
            'gu',  # Gujarati
            'kn',  # Kannada
            'ml',  # Malayalam
            'pa',  # Punjabi
            'or',  # Oriya
        ]
    
    def detect_script(self, text: str) -> str:
        """Detect if text contains Indic scripts"""
        return detect_language_script(text)
    
    def normalize_text(self, text: str) -> str:
        """
        Normalize Indic text
        - Remove zero-width characters
        - Normalize Unicode
        """
        import unicodedata
        
        # Normalize Unicode (NFC form)
        text = unicodedata.normalize('NFC', text)
        
        # Remove zero-width characters common in Indic text
        zero_width_chars = [
            '\u200b',  # Zero-width space
            '\u200c',  # Zero-width non-joiner
            '\u200d',  # Zero-width joiner
            '\ufeff',  # Zero-width no-break space
        ]
        
        for char in zero_width_chars:
            text = text.replace(char, '')
        
        return text
    
    def transliterate_to_latin(self, text: str, source_lang: str = 'hi') -> str:
        """
        Transliterate Indic text to Latin script
        This is a basic implementation - for production, use indic-trans library
        
        Args:
            text: Text in Indic script
            source_lang: Source language code (hi, ta, te, etc.)
        
        Returns:
            Transliterated text in Latin script
        """
        try:
            # Try to use indic_transliteration if available
            from indic_transliteration import sanscript
            from indic_transliteration.sanscript import transliterate
            
            # Map language codes to sanscript schemes
            script_map = {
                'hi': sanscript.DEVANAGARI,
                'bn': sanscript.BENGALI,
                'gu': sanscript.GUJARATI,
                'pa': sanscript.GURMUKHI,
                'ta': sanscript.TAMIL,
                'te': sanscript.TELUGU,
                'kn': sanscript.KANNADA,
                'ml': sanscript.MALAYALAM,
                'or': sanscript.ORIYA,
            }
            
            if source_lang in script_map:
                result = transliterate(
                    text,
                    script_map[source_lang],
                    sanscript.ITRANS
                )
                return result
            else:
                logger.warning(f"Transliteration not available for {source_lang}")
                return text
                
        except ImportError:
            logger.warning("indic_transliteration not available, returning original text")
            return text
        except Exception as e:
            logger.error(f"Error in transliteration: {str(e)}")
            return text
    
    def is_indic_text(self, text: str, threshold: float = 0.3) -> bool:
        """
        Check if text contains significant Indic script content
        
        Args:
            text: Text to check
            threshold: Minimum ratio of Indic characters (0.0 to 1.0)
        
        Returns:
            True if text contains Indic script above threshold
        """
        if not text:
            return False
        
        indic_count = 0
        total_chars = 0
        
        for char in text:
            if char.isalpha() or ord(char) > 127:  # Count alphabetic and non-ASCII
                total_chars += 1
                # Check if character is in Indic Unicode ranges
                char_code = ord(char)
                if 0x0900 <= char_code <= 0x0D7F:  # Major Indic scripts range
                    indic_count += 1
        
        if total_chars == 0:
            return False
        
        ratio = indic_count / total_chars
        return ratio >= threshold
    
    def preprocess_query(self, query: str) -> str:
        """
        Preprocess query text for better search
        - Normalize text
        - Detect and handle Indic scripts
        """
        # Normalize
        query = self.normalize_text(query)
        
        # Detect script
        script_type = self.detect_script(query)
        
        if script_type == 'indic':
            logger.info("Detected Indic script in query")
        
        return query
    
    def get_language_info(self, text: str) -> dict:
        """
        Get information about the language/script of text
        
        Returns:
            Dictionary with script type and other metadata
        """
        return {
            'script_type': self.detect_script(text),
            'is_indic': self.is_indic_text(text),
            'normalized': self.normalize_text(text)
        }

# Global instance
indic_processor = IndicProcessor()
