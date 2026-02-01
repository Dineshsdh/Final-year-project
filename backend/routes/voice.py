from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
import uuid
import os
from voice_service import voice_service
from rag_engine import rag_engine
from indic_processor import indic_processor
from models import VoiceQueryResponse
from utils.logger import logger

router = APIRouter(prefix="/voice", tags=["voice"])

@router.post("/query", response_model=VoiceQueryResponse)
async def voice_query(
    audio: UploadFile = File(...),
    conversation_id: str = None,
    top_k: int = 5,
    language: str = None
):
    """
    Process voice query: speech-to-text, RAG query, text-to-speech
    
    Args:
        audio: Audio file (wav, mp3, etc.)
        conversation_id: Optional conversation ID for context
        top_k: Number of documents to retrieve
        language: Optional language hint (e.g., 'en', 'hi')
    """
    
    logger.info(f"Received voice query, file: {audio.filename}")
    
    try:
        # Save uploaded audio
        audio_bytes = await audio.read()
        audio_path = voice_service.save_uploaded_audio(audio_bytes)
        
        # Transcribe audio to text
        transcribed_text, detected_language = voice_service.transcribe_audio(
            audio_path,
            language=language
        )
        
        logger.info(f"Transcribed: {transcribed_text}")
        
        # Clean up uploaded audio
        if os.path.exists(audio_path):
            os.remove(audio_path)
        
        # Preprocess query
        processed_query = indic_processor.preprocess_query(transcribed_text)
        
        # Generate conversation ID if not provided
        if not conversation_id:
            conversation_id = str(uuid.uuid4())
        
        # Execute RAG query
        answer, sources, processing_time = rag_engine.query(
            query_text=processed_query,
            top_k=top_k,
            conversation_id=conversation_id,
            include_sources=True
        )
        
        # Convert answer to speech
        audio_response_path = voice_service.text_to_speech(answer, language=detected_language)
        
        return VoiceQueryResponse(
            transcribed_text=transcribed_text,
            answer=answer,
            sources=sources,
            conversation_id=conversation_id,
            audio_response_path=audio_response_path,
            processing_time=processing_time
        )
    
    except Exception as e:
        logger.error(f"Error processing voice query: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error processing voice query: {str(e)}")

@router.get("/audio/{filename}")
async def get_audio_file(filename: str):
    """Retrieve generated audio file"""
    
    from config import settings
    
    audio_path = os.path.join(settings.AUDIO_TEMP_DIR, filename)
    
    if not os.path.exists(audio_path):
        raise HTTPException(status_code=404, detail="Audio file not found")
    
    return FileResponse(
        audio_path,
        media_type="audio/wav",
        filename=filename
    )

@router.post("/transcribe")
async def transcribe_only(
    audio: UploadFile = File(...),
    language: str = None
):
    """Transcribe audio to text only (no RAG query)"""
    
    try:
        # Save uploaded audio
        audio_bytes = await audio.read()
        audio_path = voice_service.save_uploaded_audio(audio_bytes)
        
        # Transcribe
        transcribed_text, detected_language = voice_service.transcribe_audio(
            audio_path,
            language=language
        )
        
        # Clean up
        if os.path.exists(audio_path):
            os.remove(audio_path)
        
        return {
            "transcribed_text": transcribed_text,
            "detected_language": detected_language
        }
    
    except Exception as e:
        logger.error(f"Error transcribing audio: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error transcribing: {str(e)}")

@router.post("/synthesize")
async def synthesize_speech(text: str, language: str = "en"):
    """Convert text to speech (no query processing)"""
    
    try:
        audio_path = voice_service.text_to_speech(text, language=language)
        
        if not audio_path:
            raise HTTPException(status_code=500, detail="Failed to generate speech")
        
        filename = os.path.basename(audio_path)
        
        return {
            "message": "Speech generated successfully",
            "audio_url": f"/voice/audio/{filename}",
            "filename": filename
        }
    
    except Exception as e:
        logger.error(f"Error synthesizing speech: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error synthesizing speech: {str(e)}")
