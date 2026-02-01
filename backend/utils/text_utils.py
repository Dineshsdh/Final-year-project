import re
from typing import List

def chunk_text(text: str, chunk_size: int = 800, overlap: int = 150) -> List[str]:
    """
    Split text into overlapping chunks with semantic boundary awareness
    
    Args:
        text: The text to chunk
        chunk_size: Maximum size of each chunk in characters
        overlap: Number of overlapping characters between chunks
    
    Returns:
        List of text chunks
    """
    if not text or len(text) == 0:
        return []
    
    # First, split by major semantic boundaries (paragraphs)
    paragraphs = re.split(r'\n\s*\n', text)
    
    chunks = []
    current_chunk = ""
    
    for para in paragraphs:
        para = para.strip()
        if not para:
            continue
        
        # If adding this paragraph exceeds chunk size
        if len(current_chunk) + len(para) + 1 > chunk_size:
            if current_chunk:
                chunks.append(current_chunk.strip())
            
            # If the paragraph itself is too long, split it further
            if len(para) > chunk_size:
                sub_chunks = _split_long_paragraph(para, chunk_size, overlap)
                chunks.extend(sub_chunks[:-1])  # Add all but last
                current_chunk = sub_chunks[-1] if sub_chunks else ""
            else:
                current_chunk = para
        else:
            if current_chunk:
                current_chunk += "\n\n" + para
            else:
                current_chunk = para
    
    # Add the last chunk
    if current_chunk.strip():
        chunks.append(current_chunk.strip())
    
    # Add overlap between chunks for context continuity
    chunks = _add_overlap(chunks, overlap)
    
    # Filter out empty or very small chunks
    chunks = [c for c in chunks if len(c.strip()) > 50]
    
    return chunks

def _split_long_paragraph(text: str, chunk_size: int, overlap: int) -> List[str]:
    """Split a long paragraph into smaller chunks at sentence boundaries"""
    # Split into sentences
    sentences = re.split(r'(?<=[.!?])\s+', text)
    
    chunks = []
    current_chunk = ""
    
    for sentence in sentences:
        sentence = sentence.strip()
        if not sentence:
            continue
        
        if len(current_chunk) + len(sentence) + 1 > chunk_size:
            if current_chunk:
                chunks.append(current_chunk.strip())
            
            # If a single sentence is too long, split by clause or word boundary
            if len(sentence) > chunk_size:
                word_chunks = _split_by_words(sentence, chunk_size)
                chunks.extend(word_chunks)
                current_chunk = ""
            else:
                current_chunk = sentence
        else:
            if current_chunk:
                current_chunk += " " + sentence
            else:
                current_chunk = sentence
    
    if current_chunk.strip():
        chunks.append(current_chunk.strip())
    
    return chunks

def _split_by_words(text: str, chunk_size: int) -> List[str]:
    """Split text by word boundaries when sentence is too long"""
    words = text.split()
    chunks = []
    current_chunk = ""
    
    for word in words:
        if len(current_chunk) + len(word) + 1 > chunk_size:
            if current_chunk:
                chunks.append(current_chunk.strip())
            current_chunk = word
        else:
            if current_chunk:
                current_chunk += " " + word
            else:
                current_chunk = word
    
    if current_chunk.strip():
        chunks.append(current_chunk.strip())
    
    return chunks

def _add_overlap(chunks: List[str], overlap: int) -> List[str]:
    """Add overlap between consecutive chunks for context continuity"""
    if len(chunks) <= 1:
        return chunks
    
    overlapped_chunks = [chunks[0]]
    
    for i in range(1, len(chunks)):
        prev_chunk = chunks[i - 1]
        curr_chunk = chunks[i]
        
        # Get the end of the previous chunk for overlap
        if len(prev_chunk) > overlap:
            # Find a good break point (sentence or word boundary)
            overlap_text = prev_chunk[-overlap:]
            
            # Try to start at a word boundary
            space_idx = overlap_text.find(' ')
            if space_idx != -1:
                overlap_text = overlap_text[space_idx + 1:]
            
            # Prepend overlap to current chunk
            overlapped_chunks.append(f"...{overlap_text} {curr_chunk}")
        else:
            overlapped_chunks.append(curr_chunk)
    
    return overlapped_chunks

def clean_text(text: str) -> str:
    """Clean and normalize text while preserving semantic content"""
    # Preserve paragraph structure
    text = re.sub(r'\n{3,}', '\n\n', text)  # Reduce multiple newlines
    
    # Clean up whitespace within lines
    lines = text.split('\n')
    cleaned_lines = []
    
    for line in lines:
        # Remove extra spaces within line
        line = re.sub(r' +', ' ', line)
        # Remove special characters but keep important punctuation and Indic scripts
        line = re.sub(r'[^\w\s\.,!?;:\-\'\"\(\)\[\]\u0900-\u097F\u0980-\u09FF\u0A00-\u0A7F\u0A80-\u0AFF\u0B00-\u0B7F\u0B80-\u0BFF\u0C00-\u0C7F\u0C80-\u0CFF\u0D00-\u0D7F]', '', line)
        cleaned_lines.append(line.strip())
    
    return '\n'.join(cleaned_lines).strip()

def detect_language_script(text: str) -> str:
    """
    Detect if text contains Indic scripts
    Returns: 'indic' or 'latin'
    """
    # Unicode ranges for major Indic scripts
    indic_ranges = [
        (0x0900, 0x097F),  # Devanagari
        (0x0980, 0x09FF),  # Bengali
        (0x0A00, 0x0A7F),  # Gurmukhi
        (0x0A80, 0x0AFF),  # Gujarati
        (0x0B00, 0x0B7F),  # Oriya
        (0x0B80, 0x0BFF),  # Tamil
        (0x0C00, 0x0C7F),  # Telugu
        (0x0C80, 0x0CFF),  # Kannada
        (0x0D00, 0x0D7F),  # Malayalam
    ]
    
    indic_char_count = 0
    total_alpha = 0
    
    for char in text:
        if char.isalpha():
            total_alpha += 1
            char_code = ord(char)
            for start, end in indic_ranges:
                if start <= char_code <= end:
                    indic_char_count += 1
                    break
    
    # Consider it Indic if more than 30% of alphabetic chars are Indic
    if total_alpha > 0 and indic_char_count / total_alpha > 0.3:
        return 'indic'
    
    return 'latin'

def extract_key_phrases(text: str, max_phrases: int = 10) -> List[str]:
    """
    Extract key phrases from text for query expansion
    Simple extraction based on capitalization and frequency
    """
    # Find capitalized phrases (proper nouns, titles)
    capitalized = re.findall(r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b', text)
    
    # Find quoted phrases
    quoted = re.findall(r'"([^"]+)"', text)
    quoted.extend(re.findall(r"'([^']+)'", text))
    
    # Combine and deduplicate
    phrases = list(set(capitalized + quoted))
    
    # Sort by length (prefer longer, more specific phrases)
    phrases.sort(key=lambda x: len(x), reverse=True)
    
    return phrases[:max_phrases]
