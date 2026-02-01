from fastapi import APIRouter, HTTPException
import uuid
from rag_engine import rag_engine
from indic_processor import indic_processor
from models import QueryRequest, QueryResponse
from utils.logger import logger

router = APIRouter(prefix="/query", tags=["query"])

@router.post("/", response_model=QueryResponse)
async def query_documents(request: QueryRequest):
    """
    Query the document collection using RAG
    
    Supports:
    - Simple queries
    - Multi-turn conversations (provide conversation_id)
    - Indic language queries
    """
    
    logger.info(f"Received query: {request.query[:100]}...")
    
    try:
        # Preprocess query (handles Indic text normalization)
        processed_query = indic_processor.preprocess_query(request.query)
        
        # Generate conversation ID if not provided
        conversation_id = request.conversation_id or str(uuid.uuid4())
        
        # Execute RAG query
        answer, sources, processing_time = rag_engine.query(
            query_text=processed_query,
            top_k=request.top_k,
            conversation_id=conversation_id,
            include_sources=request.include_sources
        )
        
        return QueryResponse(
            answer=answer,
            sources=sources if request.include_sources else [],
            conversation_id=conversation_id,
            processing_time=processing_time
        )
    
    except Exception as e:
        logger.error(f"Error processing query: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error processing query: {str(e)}")

@router.get("/history/{conversation_id}")
async def get_conversation_history(conversation_id: str, limit: int = 10):
    """Get conversation history for a specific conversation"""
    
    from database import get_db_connection
    
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT query_text, response_text, timestamp
            FROM query_history
            WHERE conversation_id = ?
            ORDER BY timestamp DESC
            LIMIT ?
        """, (conversation_id, limit))
        
        rows = cursor.fetchall()
        conn.close()
        
        history = [
            {
                "query": row['query_text'],
                "response": row['response_text'],
                "timestamp": row['timestamp']
            }
            for row in reversed(rows)
        ]
        
        return {
            "conversation_id": conversation_id,
            "history": history,
            "total_exchanges": len(history)
        }
    
    except Exception as e:
        logger.error(f"Error getting conversation history: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error getting history: {str(e)}")
