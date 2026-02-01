"""
Utility script to rebuild the vector store with improved settings.
Run this after updating the configuration to re-index existing documents.
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from database import get_db_connection
from document_processor import document_processor
from vector_store import vector_store
from config import settings, ensure_directories
from utils.logger import logger

def rebuild_vector_store():
    """Rebuild the vector store from all existing documents"""
    print("=" * 60)
    print("FusionSeek Vector Store Rebuild Utility")
    print("=" * 60)
    
    ensure_directories()
    
    # Get all documents from database
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, filename, file_path, file_type FROM documents WHERE processed = 1")
    documents = cursor.fetchall()
    conn.close()
    
    if not documents:
        print("\nNo processed documents found in database.")
        print("Upload some documents first, then run this script if needed.")
        return
    
    print(f"\nFound {len(documents)} documents to re-index")
    print(f"Settings:")
    print(f"  - Chunk Size: {settings.CHUNK_SIZE}")
    print(f"  - Chunk Overlap: {settings.CHUNK_OVERLAP}")
    print(f"  - Similarity Threshold: {settings.SIMILARITY_THRESHOLD}")
    print(f"  - Top K Results: {settings.TOP_K_RESULTS}")
    print()
    
    # Clear existing vector store
    print("Clearing existing vector store...")
    vector_store.texts = []
    vector_store.metadata = []
    import faiss
    vector_store.index = faiss.IndexFlatIP(vector_store.dimension)
    
    # Process each document
    total_chunks = 0
    failed_docs = []
    
    for doc in documents:
        doc_id = doc['id']
        filename = doc['filename']
        file_path = doc['file_path']
        file_type = doc['file_type']
        
        print(f"\nProcessing: {filename} (ID: {doc_id})")
        
        try:
            # Check if file exists
            if not os.path.exists(file_path):
                print(f"  ⚠ File not found: {file_path}")
                failed_docs.append((filename, "File not found"))
                continue
            
            # Re-process document with new chunk settings
            full_text, chunks = document_processor.process_document(file_path, file_type)
            
            if chunks:
                # Add to vector store
                num_added = vector_store.add_documents(chunks, doc_id)
                total_chunks += num_added
                print(f"  ✓ Added {num_added} chunks")
            else:
                print(f"  ⚠ No chunks extracted")
                failed_docs.append((filename, "No content extracted"))
                
        except Exception as e:
            print(f"  ✗ Error: {str(e)}")
            failed_docs.append((filename, str(e)))
            logger.error(f"Error re-processing {filename}: {str(e)}")
    
    # Save the final index
    vector_store.save_index()
    
    # Print summary
    print("\n" + "=" * 60)
    print("REBUILD COMPLETE")
    print("=" * 60)
    print(f"Total documents processed: {len(documents)}")
    print(f"Total chunks indexed: {total_chunks}")
    print(f"Failed documents: {len(failed_docs)}")
    
    if failed_docs:
        print("\nFailed documents:")
        for name, reason in failed_docs:
            print(f"  - {name}: {reason}")
    
    # Show vector store stats
    stats = vector_store.get_stats()
    print(f"\nVector Store Stats:")
    print(f"  - Total vectors: {stats['total_vectors']}")
    print(f"  - Index type: {stats['index_type']}")
    
    print("\n✓ Ready to use! Start the server with: python main.py")

if __name__ == "__main__":
    rebuild_vector_store()
