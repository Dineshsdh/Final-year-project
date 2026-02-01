from typing import List, Dict, Tuple, Optional
import time
import re
from vector_store import vector_store
from llm_service import ollama_service
from database import get_db_connection
from utils.logger import logger
from config import settings

class RAGEngine:
    """Enhanced Retrieval-Augmented Generation Engine for accurate responses"""
    
    def __init__(self):
        self.vector_store = vector_store
        self.llm_service = ollama_service
        self.top_k = settings.TOP_K_RESULTS
        self.similarity_threshold = settings.SIMILARITY_THRESHOLD
    
    def query(
        self,
        query_text: str,
        top_k: int = None,
        conversation_id: str = None,
        include_sources: bool = True
    ) -> Tuple[str, List[Dict], float]:
        """
        Process a RAG query with enhanced context building
        
        Args:
            query_text: The user's query
            top_k: Number of documents to retrieve
            conversation_id: Optional conversation ID for context
            include_sources: Whether to return source documents
        
        Returns:
            Tuple of (answer, sources, processing_time)
        """
        start_time = time.time()
        
        logger.info(f"Processing query: {query_text[:100]}...")
        
        if top_k is None:
            top_k = self.top_k
        
        # Step 1: Query expansion for better retrieval
        expanded_queries = self._expand_query(query_text)
        
        # Step 2: Retrieve relevant documents using multiple queries
        all_search_results = []
        seen_chunks = set()
        
        for q in expanded_queries:
            results = self.vector_store.search(q, top_k=top_k)
            for result in results:
                text, metadata, score = result
                chunk_key = f"{metadata['document_id']}_{metadata['chunk_index']}"
                if chunk_key not in seen_chunks:
                    seen_chunks.add(chunk_key)
                    all_search_results.append(result)
        
        # Sort by score and take top results
        all_search_results.sort(key=lambda x: x[2], reverse=True)
        search_results = all_search_results[:top_k]
        
        if not search_results:
            response = self._generate_no_results_response()
            return response, [], time.time() - start_time
        
        # Step 3: Filter and build context with relevance scoring
        context, relevant_results = self._build_enhanced_context(search_results, query_text)
        
        # Check if context is actually populated
        if not context.strip() or not relevant_results:
            response = self._generate_low_relevance_response(query_text)
            return response, [], time.time() - start_time
        
        # Step 4: Get conversation history if available
        conversation_history = []
        if conversation_id:
            conversation_history = self._get_conversation_history(conversation_id)
        
        # Step 5: Generate response using smart generation
        answer = self.llm_service.generate_smart_response(
            query=query_text,
            context=context,
            conversation_history=conversation_history if conversation_history else None
        )
        
        # Step 6: Validate and potentially improve response
        answer = self._validate_response(answer, query_text, context)
        
        # Step 7: Prepare source documents
        sources = []
        if include_sources:
            sources = self._prepare_sources(relevant_results)
        
        # Step 8: Store query in history
        if conversation_id:
            self._store_query(conversation_id, query_text, answer)
        
        processing_time = time.time() - start_time
        logger.info(f"Query processed in {processing_time:.2f}s")
        
        return answer, sources, processing_time
    
    def _expand_query(self, query: str) -> List[str]:
        """
        Expand query for better retrieval coverage
        Returns list of query variations
        """
        queries = [query]
        
        # Add query without question words for better embedding match
        question_words = ['what', 'how', 'why', 'when', 'where', 'who', 'which', 'is', 'are', 'can', 'does', 'do']
        words = query.lower().split()
        
        # Create a version without leading question words
        if words and words[0] in question_words:
            core_query = ' '.join(words[1:])
            if len(core_query) > 5:
                queries.append(core_query)
        
        # Extract key terms (nouns and important words)
        key_terms = [w for w in words if len(w) > 3 and w not in question_words]
        if len(key_terms) >= 2:
            queries.append(' '.join(key_terms))
        
        logger.info(f"Expanded query to {len(queries)} variations")
        return queries[:3]  # Limit to 3 variations
    
    def _build_enhanced_context(
        self, 
        search_results: List[Tuple[str, dict, float]],
        query: str
    ) -> Tuple[str, List[Tuple[str, dict, float]]]:
        """
        Build enhanced context with relevance indicators and deduplication
        """
        context_parts = []
        relevant_results = []
        
        # Group results by document for better organization
        doc_results = {}
        for text, metadata, score in search_results:
            if score >= self.similarity_threshold:
                doc_id = metadata['document_id']
                if doc_id not in doc_results:
                    doc_results[doc_id] = []
                doc_results[doc_id].append((text, metadata, score))
                relevant_results.append((text, metadata, score))
        
        # Build context organized by document
        source_num = 1
        for doc_id, chunks in doc_results.items():
            doc_name = self._get_document_name(doc_id)
            
            # Sort chunks by score within document
            chunks.sort(key=lambda x: x[2], reverse=True)
            
            for text, metadata, score in chunks:
                relevance = "HIGH" if score > 0.6 else "MEDIUM" if score > 0.45 else "RELEVANT"
                
                context_parts.append(f"""
---
[Source {source_num}] Document: "{doc_name}"
Relevance: {relevance} (Score: {score:.2f})
Content:
{text.strip()}
---""")
                source_num += 1
        
        return "\n".join(context_parts), relevant_results
    
    def _validate_response(self, response: str, query: str, context: str) -> str:
        """
        Validate and improve the response
        """
        if not response or len(response.strip()) < 10:
            return "I couldn't generate a proper response. Please try rephrasing your question."
        
        # Check for generic non-answers
        non_answer_patterns = [
            "i don't have access",
            "i cannot access",
            "i'm unable to access",
            "i don't see any documents",
            "no documents were provided"
        ]
        
        response_lower = response.lower()
        for pattern in non_answer_patterns:
            if pattern in response_lower and context and len(context) > 100:
                # The model incorrectly said it doesn't have access but we have context
                return f"Based on the available documents:\n\n{response}"
        
        return response
    
    def _prepare_sources(self, search_results: List[Tuple[str, dict, float]]) -> List[Dict]:
        """Prepare source documents for response with enhanced information"""
        sources = []
        seen_chunks = set()
        
        for text, metadata, score in search_results:
            doc_id = metadata['document_id']
            chunk_key = f"{doc_id}_{metadata['chunk_index']}"
            
            if chunk_key in seen_chunks:
                continue
            seen_chunks.add(chunk_key)
            
            doc_name = self._get_document_name(doc_id)
            
            # Create a meaningful excerpt
            excerpt = text[:400] + "..." if len(text) > 400 else text
            
            sources.append({
                'document_id': doc_id,
                'filename': doc_name,
                'chunk_text': excerpt,
                'similarity_score': round(score, 4),
                'relevance': 'high' if score > 0.6 else 'medium' if score > 0.45 else 'relevant'
            })
        
        return sources
    
    def _generate_no_results_response(self) -> str:
        """Generate a helpful response when no documents are found"""
        return """I don't have any documents in my knowledge base to answer your question.

**To get started:**
1. Upload relevant documents using the upload feature
2. Supported formats: PDF, DOCX, TXT, and images (PNG, JPG)
3. Once uploaded, I can answer questions about their content

Would you like to upload some documents?"""
    
    def _generate_low_relevance_response(self, query: str) -> str:
        """Generate response when documents exist but aren't relevant to query"""
        return f"""I found some documents in my knowledge base, but none contain information directly related to your question about "{query}".

**Suggestions:**
- Try rephrasing your question using different keywords
- Check if you've uploaded documents that cover this topic
- Upload additional documents that might contain this information

I'm here to help once you have relevant documents uploaded!"""
    
    def _get_document_name(self, document_id: int) -> str:
        """Get document filename from database"""
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT filename FROM documents WHERE id = ?", (document_id,))
            result = cursor.fetchone()
            conn.close()
            
            if result:
                return result['filename']
            return f"Document {document_id}"
        except Exception as e:
            logger.error(f"Error getting document name: {str(e)}")
            return f"Document {document_id}"
    
    def _get_conversation_history(self, conversation_id: str) -> List[Dict]:
        """Get conversation history from database"""
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("""
                SELECT query_text, response_text
                FROM query_history
                WHERE conversation_id = ?
                ORDER BY timestamp DESC
                LIMIT 6
            """, (conversation_id,))
            
            rows = cursor.fetchall()
            conn.close()
            
            # Convert to conversation format (reverse to get chronological order)
            history = []
            for row in reversed(rows):
                history.append({"role": "user", "content": row['query_text']})
                history.append({"role": "assistant", "content": row['response_text']})
            
            return history
        except Exception as e:
            logger.error(f"Error getting conversation history: {str(e)}")
            return []
    
    def _store_query(self, conversation_id: str, query: str, response: str):
        """Store query and response in database"""
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO query_history (conversation_id, query_text, response_text)
                VALUES (?, ?, ?)
            """, (conversation_id, query, response))
            conn.commit()
            conn.close()
        except Exception as e:
            logger.error(f"Error storing query history: {str(e)}")

# Global instance
rag_engine = RAGEngine()
