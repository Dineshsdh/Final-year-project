# FusionSeek Installation Guide

## Quick Install (Core Dependencies)

Install in this order to avoid conflicts:

### 1. Core Framework
```bash
pip install fastapi uvicorn python-multipart requests aiofiles pydantic-settings numpy
```

### 2. Document Processing
```bash
pip install pdfplumber python-docx Pillow pytesseract
```

### 3. ML/AI Libraries 
```bash
pip install sentence-transformers faiss-cpu
```

### 4. Whisper (Voice Input)
```bash
pip install openai-whisper
```

### 5. Indic Language Support
```bash
pip install indic-transliteration
```

### 6. TTS (Voice Output) - OPTIONAL
```bash
# Option 1: pyttsx3 (Offline, lighter)
pip install pyttsx3

# Option 2: gTTS (Requires internet)
pip install gtts
```

## Minimal Setup (Without Voice)

If you want to skip voice features:

```bash
pip install fastapi uvicorn python-multipart pdfplumber python-docx Pillow sentence-transformers faiss-cpu requests aiofiles pydantic-settings
```

## Troubleshooting

### If faiss-cpu fails:
```bash
# Try specific version
pip install faiss-cpu==1.13.2
```

### If openai-whisper fails:
- Voice input will be disabled
- System will work for text queries only

### If pyttsx3 fails:
- Voice output will be disabled
- You'll still get text responses

## Platform-Specific

### Windows
- May need Visual C++ Build Tools for some packages
- Tesseract: Download installer separately

### Linux
```bash
sudo apt-get install tesseract-ocr
```

### Mac
```bash
brew install tesseract
```
