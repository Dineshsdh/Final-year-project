import requests
import json
from typing import List, Dict, Optional
from utils.logger import logger
from config import settings

class OllamaService:
    """Service for interacting with Ollama LLM with enhanced prompting for accurate responses"""
    
    def __init__(self):
        self.base_url = settings.OLLAMA_BASE_URL
        self.model = settings.OLLAMA_MODEL
        self.timeout = settings.OLLAMA_TIMEOUT
        self.temperature = getattr(settings, 'LLM_TEMPERATURE', 0.3)
        self.context_window = getattr(settings, 'LLM_CONTEXT_WINDOW', 4096)
        self.max_tokens = getattr(settings, 'LLM_MAX_TOKENS', 1024)
    
    def check_availability(self) -> bool:
        """Check if Ollama is available"""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            return response.status_code == 200
        except Exception as e:
            logger.warning(f"Ollama not available: {str(e)}")
            return False
    
    def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        context: Optional[str] = None,
        temperature: float = None,
        query_type: str = "general"
    ) -> str:
        """
        Generate response using Ollama with enhanced prompting
        
        Args:
            prompt: The user prompt
            system_prompt: Optional system prompt
            context: Optional context from retrieved documents
            temperature: Sampling temperature (defaults to config value)
            query_type: Type of query for specialized prompting
        
        Returns:
            Generated text response
        """
        try:
            # Use configured temperature if not specified
            if temperature is None:
                temperature = self.temperature
            
            # Build the full prompt with enhanced structure
            full_prompt = self._build_enhanced_prompt(prompt, system_prompt, context, query_type)
            
            logger.info(f"Generating response for prompt length: {len(full_prompt)}")
            
            # Call Ollama API with optimized settings
            response = requests.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": full_prompt,
                    "stream": False,
                    "options": {
                        "temperature": temperature,
                        "num_ctx": self.context_window,
                        "num_predict": self.max_tokens,
                        "top_p": 0.85,           # More focused sampling
                        "top_k": 40,             # Limit vocabulary
                        "repeat_penalty": 1.15,  # Reduce repetition
                        "stop": ["User:", "Human:", "Question:"]  # Stop tokens
                    }
                },
                timeout=self.timeout
            )
            
            if response.status_code == 200:
                result = response.json()
                generated_text = result.get('response', '')
                # Clean up the response
                generated_text = self._post_process_response(generated_text)
                logger.info(f"Generated response length: {len(generated_text)}")
                return generated_text
            else:
                logger.error(f"Ollama API error: {response.status_code}")
                return "I apologize, but I'm having trouble generating a response right now."
        
        except requests.exceptions.Timeout:
            logger.error("Ollama request timed out")
            return "The request timed out. Please try again with a shorter query."
        except Exception as e:
            logger.error(f"Error generating response: {str(e)}")
            return f"An error occurred: {str(e)}"
    
    def _build_enhanced_prompt(
        self,
        query: str,
        system_prompt: Optional[str] = None,
        context: Optional[str] = None,
        query_type: str = "general"
    ) -> str:
        """Build an enhanced prompt for accurate LLM responses"""
        
        if system_prompt is None:
            system_prompt = self._get_system_prompt(query_type)
        
        prompt_parts = [f"### System Instructions ###\n{system_prompt}"]
        
        if context:
            prompt_parts.append(f"""
### Document Context ###
The following information was retrieved from the user's uploaded documents. Use ONLY this information to answer the question:

{context}

### End of Document Context ###""")
        
        # Add structured query format
        prompt_parts.append(f"""
### User Question ###
{query}

### Your Response ###
Based on the document context provided above, here is my answer:
""")
        
        return "\n".join(prompt_parts)
    
    def _get_system_prompt(self, query_type: str = "general") -> str:
        """Get specialized system prompt based on query type"""
        
        base_prompt = """You are FusionSeek, an intelligent and precise document assistant. Your primary function is to help users find and understand information from their uploaded documents.

CRITICAL INSTRUCTIONS - FOLLOW EXACTLY:

1. **Answer ONLY from the provided document context.** Do not use any external knowledge or make assumptions beyond what is explicitly stated in the documents.

2. **Be accurate and specific.** Quote relevant passages when possible. Use exact terminology from the documents.

3. **Structure your response clearly:**
   - Start with a direct answer to the question
   - Provide supporting details from the documents
   - Cite the source document name when referencing specific information

4. **If information is incomplete or not found:**
   - Clearly state what information IS available in the documents
   - Indicate what specific aspect could not be found
   - Suggest what additional documents might help

5. **Never fabricate information.** If the documents don't contain the answer, say so clearly.

6. **Be concise but comprehensive.** Include all relevant details without unnecessary padding.

7. **For numerical data, dates, or statistics:** Quote them exactly as they appear in the documents."""

        # Add specialized instructions based on query type
        if query_type == "factual":
            base_prompt += """

ADDITIONAL INSTRUCTIONS FOR FACTUAL QUERIES:
- Prioritize exact quotes and specific data points
- Cross-reference information across multiple document sections if available
- Highlight any discrepancies between sources"""
        
        elif query_type == "summary":
            base_prompt += """

ADDITIONAL INSTRUCTIONS FOR SUMMARY REQUESTS:
- Provide a structured overview of the main points
- Use bullet points for clarity
- Include key findings, conclusions, or recommendations from the documents"""
        
        elif query_type == "comparison":
            base_prompt += """

ADDITIONAL INSTRUCTIONS FOR COMPARISON QUERIES:
- Create a structured comparison of the relevant items
- Highlight similarities and differences
- Use tables or lists when appropriate"""
        
        return base_prompt
    
    def _post_process_response(self, response: str) -> str:
        """Clean up and improve the generated response"""
        if not response:
            return response
        
        # Remove any repeated "Based on the document context" phrases
        lines = response.strip().split('\n')
        cleaned_lines = []
        for line in lines:
            # Skip duplicate introductory phrases
            if line.strip().lower().startswith('based on the document context provided above'):
                if cleaned_lines:  # Only skip if we already have content
                    continue
            cleaned_lines.append(line)
        
        response = '\n'.join(cleaned_lines).strip()
        
        # Remove trailing repetitions
        if len(response) > 100:
            # Check for obvious repetition patterns
            half = len(response) // 2
            if response[half:half+50] in response[:half]:
                response = response[:half]
        
        return response
    
    def _detect_query_type(self, query: str) -> str:
        """Detect the type of query for specialized handling"""
        query_lower = query.lower()
        
        # Summary queries
        summary_keywords = ['summarize', 'summary', 'overview', 'brief', 'main points', 'key points']
        if any(kw in query_lower for kw in summary_keywords):
            return "summary"
        
        # Comparison queries
        comparison_keywords = ['compare', 'difference', 'versus', 'vs', 'contrast', 'similarities']
        if any(kw in query_lower for kw in comparison_keywords):
            return "comparison"
        
        # Factual queries (default for most document questions)
        factual_keywords = ['what is', 'what are', 'how many', 'when', 'where', 'who', 'which', 'define', 'explain']
        if any(kw in query_lower for kw in factual_keywords):
            return "factual"
        
        return "general"
    
    def generate_with_conversation(
        self,
        query: str,
        conversation_history: List[Dict[str, str]],
        context: Optional[str] = None
    ) -> str:
        """
        Generate response with conversation history
        
        Args:
            query: Current user query
            conversation_history: List of previous messages
            context: Retrieved context from documents
        
        Returns:
            Generated response
        """
        # Detect query type for specialized handling
        query_type = self._detect_query_type(query)
        
        # Build prompt with conversation history
        prompt_parts = [f"### System Instructions ###\n{self._get_system_prompt(query_type)}"]
        
        # Add conversation history
        prompt_parts.append("\n### Conversation History ###")
        for msg in conversation_history[-6:]:  # Keep last 6 exchanges
            role = "User" if msg['role'] == 'user' else "Assistant"
            prompt_parts.append(f"{role}: {msg['content']}")
        
        # Add context if provided
        if context:
            prompt_parts.append(f"""
### Document Context ###
{context}
### End of Document Context ###""")
        
        # Add current query with clear formatting
        prompt_parts.append(f"""
### Current Question ###
User: {query}

### Your Response ###
Based on the conversation history and document context, here is my answer:
""")
        
        full_prompt = "\n".join(prompt_parts)
        
        return self.generate(full_prompt, temperature=self.temperature, query_type=query_type)
    
    def generate_smart_response(
        self,
        query: str,
        context: Optional[str] = None,
        conversation_history: Optional[List[Dict[str, str]]] = None
    ) -> str:
        """
        Smart generation that auto-detects query type and optimizes response
        
        Args:
            query: User query
            context: Document context
            conversation_history: Optional conversation history
        
        Returns:
            Optimized response
        """
        # Detect query type
        query_type = self._detect_query_type(query)
        
        logger.info(f"Detected query type: {query_type}")
        
        if conversation_history:
            return self.generate_with_conversation(query, conversation_history, context)
        else:
            return self.generate(query, context=context, query_type=query_type)

# Global instance
ollama_service = OllamaService()
