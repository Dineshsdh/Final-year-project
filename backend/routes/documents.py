from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
import os
import shutil
from datetime import datetime
from typing import List
from database import get_db_connection
from document_processor import document_processor
from vector_store import vector_store
from models import (
    DocumentUploadResponse,
    DocumentInfo,
    DocumentListResponse,
    ProcessDocumentRequest,
    ProcessDocumentResponse
)
from config import settings
from utils.logger import logger

router = APIRouter(prefix="/documents", tags=["documents"])

@router.post("/upload", response_model=DocumentUploadResponse)
async def upload_document(file: UploadFile = File(...)):
    """Upload a document for processing"""
    
    # Validate file extension
    file_ext = os.path.splitext(file.filename)[1].lower()
    if file_ext not in settings.ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"File type {file_ext} not supported. Allowed types: {settings.ALLOWED_EXTENSIONS}"
        )
    
    logger.info(f"Uploading file: {file.filename}")
    
    try:
        # Save file
        file_path = os.path.join(settings.UPLOAD_DIR, file.filename)
        
        # Check if file already exists
        if os.path.exists(file_path):
            # Add timestamp to filename
            base_name = os.path.splitext(file.filename)[0]
            file_path = os.path.join(
                settings.UPLOAD_DIR,
                f"{base_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}{file_ext}"
            )
        
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Store in database
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO documents (filename, file_path, file_type, processed)
            VALUES (?, ?, ?, 0)
            """,
            (file.filename, file_path, file_ext)
        )
        conn.commit()
        doc_id = cursor.lastrowid
        
        # Get timestamp
        cursor.execute("SELECT upload_timestamp FROM documents WHERE id = ?", (doc_id,))
        timestamp = cursor.fetchone()['upload_timestamp']
        conn.close()
        
        logger.info(f"File uploaded successfully with ID: {doc_id}")
        
        return DocumentUploadResponse(
            id=doc_id,
            filename=file.filename,
            file_type=file_ext,
            message="File uploaded successfully. Use /documents/process to process it.",
            upload_timestamp=timestamp
        )
    
    except Exception as e:
        logger.error(f"Error uploading file: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error uploading file: {str(e)}")

@router.post("/process", response_model=ProcessDocumentResponse)
async def process_document(request: ProcessDocumentRequest):
    """Process an uploaded document and add it to the vector store"""
    
    logger.info(f"Processing document ID: {request.document_id}")
    
    try:
        # Get document from database
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, filename, file_path, file_type, processed FROM documents WHERE id = ?",
            (request.document_id,)
        )
        doc = cursor.fetchone()
        
        if not doc:
            raise HTTPException(status_code=404, detail="Document not found")
        
        if doc['processed']:
            logger.info(f"Document {request.document_id} already processed")
            return ProcessDocumentResponse(
                document_id=request.document_id,
                filename=doc['filename'],
                chunks_created=0,
                message="Document already processed"
            )
        
        # Process document
        full_text, chunks = document_processor.process_document(
            doc['file_path'],
            doc['file_type']
        )
        
        # Store full text in database
        cursor.execute(
            "UPDATE documents SET content = ?, processed = 1 WHERE id = ?",
            (full_text, request.document_id)
        )
        
        # Store chunks in database
        for i, chunk in enumerate(chunks):
            cursor.execute(
                """
                INSERT INTO chunks (document_id, chunk_index, text_content)
                VALUES (?, ?, ?)
                """,
                (request.document_id, i, chunk)
            )
        
        conn.commit()
        conn.close()
        
        # Add to vector store
        num_chunks = vector_store.add_documents(chunks, request.document_id)
        
        logger.info(f"Document {request.document_id} processed: {num_chunks} chunks created")
        
        return ProcessDocumentResponse(
            document_id=request.document_id,
            filename=doc['filename'],
            chunks_created=num_chunks,
            message="Document processed successfully"
        )
    
    except Exception as e:
        logger.error(f"Error processing document: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error processing document: {str(e)}")

@router.get("/list", response_model=DocumentListResponse)
async def list_documents():
    """List all uploaded documents"""
    
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT 
                d.id, d.filename, d.file_path, d.file_type, 
                d.upload_timestamp, d.processed,
                COUNT(c.id) as chunk_count
            FROM documents d
            LEFT JOIN chunks c ON d.id = c.document_id
            GROUP BY d.id
            ORDER BY d.upload_timestamp DESC
        """)
        
        rows = cursor.fetchall()
        conn.close()
        
        documents = [
            DocumentInfo(
                id=row['id'],
                filename=row['filename'],
                file_path=row['file_path'],
                file_type=row['file_type'],
                upload_timestamp=row['upload_timestamp'],
                processed=bool(row['processed']),
                chunk_count=row['chunk_count']
            )
            for row in rows
        ]
        
        return DocumentListResponse(
            documents=documents,
            total=len(documents)
        )
    
    except Exception as e:
        logger.error(f"Error listing documents: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error listing documents: {str(e)}")

@router.delete("/{document_id}")
async def delete_document(document_id: int):
    """Delete a document and its chunks from the system"""
    
    logger.info(f"Deleting document ID: {document_id}")
    
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Get document info
        cursor.execute("SELECT file_path FROM documents WHERE id = ?", (document_id,))
        doc = cursor.fetchone()
        
        if not doc:
            raise HTTPException(status_code=404, detail="Document not found")
        
        # Delete file
        if os.path.exists(doc['file_path']):
            os.remove(doc['file_path'])
        
        # Delete from vector store
        vector_store.delete_document(document_id)
        
        # Delete chunks from database
        cursor.execute("DELETE FROM chunks WHERE document_id = ?", (document_id,))
        
        # Delete document from database
        cursor.execute("DELETE FROM documents WHERE id = ?", (document_id,))
        
        conn.commit()
        conn.close()
        
        logger.info(f"Document {document_id} deleted successfully")
        
        return {"message": "Document deleted successfully", "document_id": document_id}
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting document: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error deleting document: {str(e)}")
