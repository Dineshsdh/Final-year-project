import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

# Import configurations and utilities
from config import settings, ensure_directories
from utils.logger import logger
from database import init_db

# Import routes
from routes import documents, query, voice, health

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events"""
    # Startup
    logger.info("=" * 60)
    logger.info("FusionSeek - Offline Multimodal RAG System (API Server)")
    logger.info("=" * 60)
    
    # Ensure all directories exist
    ensure_directories()
    logger.info("Directories initialized")
    
    # Initialize database
    init_db()
    logger.info("Database initialized")
    
    # Initialize vector store (will auto-load if exists)
    from vector_store import vector_store
    logger.info(f"Vector store loaded with {vector_store.get_stats()['total_vectors']} vectors")
    
    # Check Ollama availability
    from llm_service import ollama_service
    if ollama_service.check_availability():
        logger.info(f"✓ Ollama is available (model: {settings.OLLAMA_MODEL})")
    else:
        logger.warning("⚠ Ollama is not available. Please start Ollama service.")
    
    logger.info(f"API Server running at http://localhost:8000")
    logger.info(f"API documentation: http://localhost:8000/docs")
    logger.info(f"Frontend: http://localhost:3000 (run separately)")
    logger.info("=" * 60)
    
    yield
    
    # Shutdown
    logger.info("Shutting down FusionSeek...")
    
    # Cleanup old audio files
    from voice_service import voice_service
    voice_service.cleanup_old_audio_files()
    logger.info("Cleanup complete")

# Create FastAPI app
app = FastAPI(
    title="FusionSeek API",
    description="Offline Multimodal RAG System with Indic NLP and Voice Intelligence",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware - Allow requests from React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health.router)
app.include_router(documents.router)
app.include_router(query.router)
app.include_router(voice.router)

@app.get("/")
def read_root():
    """API root endpoint"""
    return {
        "name": "FusionSeek API",
        "description": "Offline Multimodal RAG System",
        "version": "1.0.0",
        "features": [
            "Document upload and processing (PDF, DOCX, images)",
            "Semantic search with FAISS",
            "RAG with Ollama LLM",
            "Indic language support",
            "Voice queries with Whisper",
            "Text-to-speech responses"
        ],
        "endpoints": {
            "docs": "/docs",
            "health": "/health",
            "upload": "/documents/upload",
            "process": "/documents/process",
            "query": "/query",
            "voice_query": "/voice/query"
        },
        "frontend": "http://localhost:3000",
        "status": "online"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=False,  # Disabled for better performance
        log_level="info"
    )
