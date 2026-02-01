from fastapi import APIRouter
from llm_service import ollama_service
from vector_store import vector_store
from database import get_db_connection
from utils.logger import logger
from models import HealthResponse

router = APIRouter(prefix="/health", tags=["health"])

@router.get("/", response_model=HealthResponse)
async def health_check():
    """Check system health and status"""
    
    logger.info("Health check requested")
    
    try:
        # Check Ollama availability
        ollama_available = ollama_service.check_availability()
        
        # Get vector store stats
        vector_stats = vector_store.get_stats()
        
        # Count documents in database
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) as count FROM documents WHERE processed = 1")
        doc_count = cursor.fetchone()['count']
        conn.close()
        
        status = "healthy" if ollama_available else "degraded"
        
        return HealthResponse(
            status=status,
            ollama_available=ollama_available,
            documents_indexed=doc_count,
            vector_store_size=vector_stats['total_vectors']
        )
    
    except Exception as e:
        logger.error(f"Health check error: {str(e)}")
        return HealthResponse(
            status="unhealthy",
            ollama_available=False,
            documents_indexed=0,
            vector_store_size=0
        )

@router.get("/stats")
async def get_system_stats():
    """Get detailed system statistics"""
    
    try:
        # Vector store stats
        vector_stats = vector_store.get_stats()
        
        # Database stats
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) as count FROM documents")
        total_docs = cursor.fetchone()['count']
        
        cursor.execute("SELECT COUNT(*) as count FROM documents WHERE processed = 1")
        processed_docs = cursor.fetchone()['count']
        
        cursor.execute("SELECT COUNT(*) as count FROM chunks")
        total_chunks = cursor.fetchone()['count']
        
        cursor.execute("SELECT COUNT(DISTINCT conversation_id) as count FROM query_history")
        total_conversations = cursor.fetchone()['count']
        
        cursor.execute("SELECT COUNT(*) as count FROM query_history")
        total_queries = cursor.fetchone()['count']
        
        conn.close()
        
        return {
            "documents": {
                "total": total_docs,
                "processed": processed_docs,
                "unprocessed": total_docs - processed_docs
            },
            "chunks": {
                "total": total_chunks
            },
            "vector_store": vector_stats,
            "conversations": {
                "total": total_conversations,
                "total_queries": total_queries
            }
        }
    
    except Exception as e:
        logger.error(f"Error getting stats: {str(e)}")
        return {"error": str(e)}
