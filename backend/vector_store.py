import os
import pickle
import numpy as np
from typing import List, Tuple
import faiss
import requests
from utils.logger import logger
from config import settings

class VectorStore:
    """Enhanced FAISS vector store with cosine similarity using Nomic embeddings via Ollama"""
    
    def __init__(self):
        self.index = None
        self.texts = []  # Store the actual text chunks
        self.metadata = []  # Store metadata (document_id, chunk_index)
        self.dimension = settings.EMBEDDING_DIMENSION  # 768 for nomic-embed-text
        self.embedding_model = settings.EMBEDDING_MODEL  # nomic-embed-text
        self.ollama_url = f"{settings.OLLAMA_BASE_URL}/api/embeddings"
        self.index_path = os.path.join(settings.VECTOR_STORE_PATH, "faiss_index.bin")
        self.data_path = os.path.join(settings.VECTOR_STORE_PATH, "vector_data.pkl")
        
        self._initialize()
    
    def _initialize(self):
        """Initialize vector store and load or create index"""
        logger.info("Initializing vector store with Nomic embeddings via Ollama...")
        logger.info(f"Embedding model: {self.embedding_model}, Dimension: {self.dimension}")
        
        # Load existing index if available
        if os.path.exists(self.index_path) and os.path.exists(self.data_path):
            self.load_index()
        else:
            # Create new index using Inner Product (for cosine similarity with normalized vectors)
            self.index = faiss.IndexFlatIP(self.dimension)
            logger.info("Created new FAISS index with Inner Product (cosine similarity)")
    
    def _get_embedding(self, text: str) -> np.ndarray:
        """Get embedding for a single text using Ollama API"""
        try:
            response = requests.post(
                self.ollama_url,
                json={
                    "model": self.embedding_model,
                    "prompt": text
                },
                timeout=settings.OLLAMA_TIMEOUT
            )
            response.raise_for_status()
            embedding = response.json().get("embedding", [])
            return np.array(embedding, dtype='float32')
        except Exception as e:
            logger.error(f"Error getting embedding from Ollama: {str(e)}")
            raise
    
    def _get_embeddings_batch(self, texts: List[str]) -> np.ndarray:
        """Get embeddings for multiple texts using Ollama API"""
        embeddings = []
        for text in texts:
            embedding = self._get_embedding(text)
            embeddings.append(embedding)
        return np.array(embeddings, dtype='float32')
    
    def _normalize_vectors(self, vectors: np.ndarray) -> np.ndarray:
        """Normalize vectors for cosine similarity"""
        norms = np.linalg.norm(vectors, axis=1, keepdims=True)
        norms[norms == 0] = 1  # Prevent division by zero
        return vectors / norms
    
    def add_documents(self, texts: List[str], document_id: int) -> int:
        """
        Add document chunks to the vector store with normalized embeddings
        
        Args:
            texts: List of text chunks
            document_id: ID of the document
        
        Returns:
            Number of chunks added
        """
        if not texts:
            return 0
        
        logger.info(f"Adding {len(texts)} chunks for document {document_id}")
        
        # Generate embeddings using Ollama API
        embeddings = self._get_embeddings_batch(texts)
        
        # Normalize for cosine similarity
        embeddings = self._normalize_vectors(embeddings)
        
        # Add to index
        self.index.add(embeddings)
        
        # Store metadata
        for i, text in enumerate(texts):
            self.texts.append(text)
            self.metadata.append({
                'document_id': document_id,
                'chunk_index': i
            })
        
        logger.info(f"Added {len(texts)} vectors to index. Total vectors: {self.index.ntotal}")
        
        # Save index
        self.save_index()
        
        return len(texts)
    
    def search(self, query: str, top_k: int = 5) -> List[Tuple[str, dict, float]]:
        """
        Search for similar chunks using cosine similarity
        
        Args:
            query: Query text
            top_k: Number of results to return
        
        Returns:
            List of (text, metadata, similarity_score) tuples
        """
        if self.index.ntotal == 0:
            logger.warning("Vector store is empty")
            return []
        
        logger.info(f"Searching for: {query[:50]}...")
        
        # Generate query embedding using Ollama API
        query_embedding = self._get_embedding(query).reshape(1, -1)
        query_embedding = self._normalize_vectors(query_embedding)
        
        # Search - with Inner Product on normalized vectors, higher is better (cosine similarity)
        top_k = min(top_k, self.index.ntotal)
        similarities, indices = self.index.search(query_embedding, top_k)
        
        # Prepare results
        results = []
        for sim, idx in zip(similarities[0], indices[0]):
            if idx < len(self.texts) and idx >= 0:
                # For normalized vectors with IP index, similarity is already cosine similarity [0, 1]
                # Clamp to valid range
                similarity_score = max(0.0, min(1.0, float(sim)))
                
                results.append((
                    self.texts[idx],
                    self.metadata[idx],
                    similarity_score
                ))
        
        # Sort by similarity score (descending)
        results.sort(key=lambda x: x[2], reverse=True)
        
        logger.info(f"Found {len(results)} results, top score: {results[0][2]:.4f}" if results else "No results")
        return results
    
    def hybrid_search(self, query: str, top_k: int = 5) -> List[Tuple[str, dict, float]]:
        """
        Hybrid search combining semantic and keyword matching
        
        Args:
            query: Query text
            top_k: Number of results to return
        
        Returns:
            List of (text, metadata, combined_score) tuples
        """
        # Get semantic search results
        semantic_results = self.search(query, top_k=top_k * 2)
        
        # Add keyword matching bonus
        query_terms = set(query.lower().split())
        
        scored_results = []
        for text, metadata, semantic_score in semantic_results:
            # Calculate keyword overlap
            text_terms = set(text.lower().split())
            keyword_overlap = len(query_terms.intersection(text_terms)) / max(len(query_terms), 1)
            
            # Combine scores (70% semantic, 30% keyword)
            combined_score = 0.7 * semantic_score + 0.3 * keyword_overlap
            
            scored_results.append((text, metadata, combined_score))
        
        # Sort by combined score
        scored_results.sort(key=lambda x: x[2], reverse=True)
        
        return scored_results[:top_k]
    
    def delete_document(self, document_id: int) -> int:
        """
        Delete all chunks for a document
        Note: FAISS doesn't support deletion, so we rebuild the index
        
        Args:
            document_id: ID of document to delete
        
        Returns:
            Number of chunks deleted
        """
        logger.info(f"Deleting document {document_id} from vector store")
        
        # Find indices to keep
        indices_to_keep = [
            i for i, meta in enumerate(self.metadata)
            if meta['document_id'] != document_id
        ]
        
        deleted_count = len(self.metadata) - len(indices_to_keep)
        
        if deleted_count == 0:
            return 0
        
        # Rebuild index with remaining documents
        self.texts = [self.texts[i] for i in indices_to_keep]
        self.metadata = [self.metadata[i] for i in indices_to_keep]
        
        # Create new index with Inner Product
        self.index = faiss.IndexFlatIP(self.dimension)
        
        # Re-add embeddings using Ollama API
        if self.texts:
            embeddings = self._get_embeddings_batch(self.texts)
            embeddings = self._normalize_vectors(embeddings)
            self.index.add(embeddings)
        
        self.save_index()
        logger.info(f"Deleted {deleted_count} chunks")
        
        return deleted_count
    
    def save_index(self):
        """Save index and metadata to disk"""
        os.makedirs(settings.VECTOR_STORE_PATH, exist_ok=True)
        
        # Save FAISS index
        faiss.write_index(self.index, self.index_path)
        
        # Save texts and metadata
        with open(self.data_path, 'wb') as f:
            pickle.dump({
                'texts': self.texts,
                'metadata': self.metadata
            }, f)
        
        logger.info("Vector store saved")
    
    def load_index(self):
        """Load index and metadata from disk"""
        try:
            # Load FAISS index
            self.index = faiss.read_index(self.index_path)
            
            # Load texts and metadata
            with open(self.data_path, 'rb') as f:
                data = pickle.load(f)
                self.texts = data['texts']
                self.metadata = data['metadata']
            
            logger.info(f"Loaded vector store with {self.index.ntotal} vectors")
        except Exception as e:
            logger.error(f"Error loading index: {str(e)}")
            # Create new index if loading fails
            self.index = faiss.IndexFlatIP(self.dimension)
            self.texts = []
            self.metadata = []
    
    def get_stats(self) -> dict:
        """Get vector store statistics"""
        return {
            'total_vectors': self.index.ntotal if self.index else 0,
            'dimension': self.dimension,
            'total_chunks': len(self.texts),
            'index_type': 'Inner Product (Cosine Similarity)'
        }
    
    def rebuild_index(self):
        """Rebuild the entire index with current texts"""
        logger.info("Rebuilding vector store index...")
        
        if not self.texts:
            self.index = faiss.IndexFlatIP(self.dimension)
            return
        
        # Re-encode all texts using Ollama API
        logger.info(f"Re-encoding {len(self.texts)} text chunks...")
        embeddings = self._get_embeddings_batch(self.texts)
        embeddings = self._normalize_vectors(embeddings)
        
        # Create new index and add embeddings
        self.index = faiss.IndexFlatIP(self.dimension)
        self.index.add(embeddings)
        
        self.save_index()
        logger.info(f"Rebuilt index with {self.index.ntotal} vectors")

# Global instance
vector_store = VectorStore()
