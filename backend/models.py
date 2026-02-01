from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

# Document Models
class DocumentUploadResponse(BaseModel):
    id: int
    filename: str
    file_type: str
    message: str
    upload_timestamp: datetime

class DocumentInfo(BaseModel):
    id: int
    filename: str
    file_path: str
    file_type: str
    upload_timestamp: datetime
    processed: bool
    chunk_count: Optional[int] = 0

class DocumentListResponse(BaseModel):
    documents: List[DocumentInfo]
    total: int

# Query Models
class QueryRequest(BaseModel):
    query: str = Field(..., min_length=1, description="The query text")
    conversation_id: Optional[str] = None
    top_k: Optional[int] = 5
    include_sources: Optional[bool] = True

class SourceDocument(BaseModel):
    document_id: int
    filename: str
    chunk_text: str
    similarity_score: float

class QueryResponse(BaseModel):
    answer: str
    sources: Optional[List[SourceDocument]] = []
    conversation_id: str
    processing_time: float

# Voice Models
class VoiceQueryRequest(BaseModel):
    conversation_id: Optional[str] = None
    top_k: Optional[int] = 5
    language: Optional[str] = "en"

class VoiceQueryResponse(BaseModel):
    transcribed_text: str
    answer: str
    sources: Optional[List[SourceDocument]] = []
    conversation_id: str
    audio_response_path: Optional[str] = None
    processing_time: float

# Processing Models
class ProcessDocumentRequest(BaseModel):
    document_id: int

class ProcessDocumentResponse(BaseModel):
    document_id: int
    filename: str
    chunks_created: int
    message: str

# Health Check
class HealthResponse(BaseModel):
    status: str
    ollama_available: bool
    documents_indexed: int
    vector_store_size: int
