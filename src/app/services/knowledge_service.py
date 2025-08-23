import chromadb
from chromadb.utils import embedding_functions
import uuid
import time
import logging
import hashlib

logger = logging.getLogger(__name__)

class KnowledgeBaseService:
    """
    Manages the AI's long-term memory using a ChromaDB vector store.
    Implements Kim's "Learning Loop" for the OCM AI Co-Pilot.
    """
    def __init__(self, host="vector-db", port=8000):
        self.host = host
        self.port = port
        self.client = None
        self.embedding_function = None
        self.collection = None
        self._max_retries = 3
        self._retry_delay = 1  # seconds
    
    def _ensure_connected(self):
        """Lazy initialization of ChromaDB client and collection with retry logic."""
        if self.client is None:
            for attempt in range(self._max_retries):
                try:
                    logger.info(f"Connecting to ChromaDB at {self.host}:{self.port} (attempt {attempt + 1}/{self._max_retries})")
                    
                    # The client connects to the ChromaDB container using its service name.
                    self.client = chromadb.HttpClient(host=self.host, port=self.port)
                    
                    # For now, we'll use pre-computed embeddings to avoid model download issues
                    # This allows us to test the learning loop functionality immediately
                    self.embedding_function = None
                    
                    # Get or create a "collection" which is like a table in a traditional DB.
                    self.collection = self.client.get_or_create_collection(
                        name="ocm_corrections",
                        metadata={
                            "description": "AI correction memories for the OCM Co-Pilot Learning Loop",
                            "created_by": "OCM_AI_Co-Pilot",
                            "version": "1.0"
                        }
                    )
                    
                    logger.info("Successfully connected to ChromaDB and initialized collection")
                    return
                    
                except Exception as e:
                    logger.warning(f"ChromaDB connection attempt {attempt + 1} failed: {e}")
                    if attempt < self._max_retries - 1:
                        time.sleep(self._retry_delay)
                    else:
                        logger.error(f"Failed to connect to ChromaDB after {self._max_retries} attempts")
                        raise RuntimeError(f"Could not establish ChromaDB connection: {e}")

    def _simple_embedding(self, text: str) -> list[float]:
        """
        Create a simple embedding based on text content.
        This is a fallback when sentence transformers aren't available.
        """
        # Simple hash-based embedding for basic similarity
        text_lower = text.lower()
        words = text_lower.split()
        
        # Create a fixed-size embedding (128 dimensions)
        embedding = [0.0] * 128
        for i, word in enumerate(words[:32]):  # Use first 32 words
            word_hash = int(hashlib.md5(word.encode()).hexdigest()[:8], 16)
            for j in range(4):  # Each word affects 4 dimensions
                idx = (i * 4 + j) % 128
                embedding[idx] = ((word_hash >> (j * 8)) & 0xFF) / 255.0
        
        # Normalize the embedding
        magnitude = sum(x**2 for x in embedding) ** 0.5
        if magnitude > 0:
            embedding = [x / magnitude for x in embedding]
        
        return embedding

    def add_correction_memory(self, worksheet_name: str, ai_action: str, human_correction: str):
        """
        Creates and stores a "memory" of a human correction.
        """
        self._ensure_connected()
        
        if self.collection is None:
            raise RuntimeError("ChromaDB collection not initialized")
        
        # The document we want to embed is the description of the AI's mistake.
        document_text = f"For worksheet '{worksheet_name}', the AI suggested: '{ai_action}'. The human corrected it to: '{human_correction}'."
        
        # Generate a simple embedding for the document
        embedding = self._simple_embedding(document_text)
        
        self.collection.add(
            documents=[document_text],
            embeddings=[embedding],
            metadatas=[{
                "worksheet_name": worksheet_name,
                "ai_action": ai_action,
                "human_correction": human_correction
            }],
            ids=[str(uuid.uuid4())] # Every memory needs a unique ID
        )

    def retrieve_relevant_memories(self, worksheet_name: str, n_results: int = 3) -> list[str]:
        """
        Retrieves the most relevant past corrections for a given worksheet.
        """
        self._ensure_connected()
        
        # The query text is the context for which we want to find memories.
        query_text = f"Analyzing worksheet: {worksheet_name}"
        
        # Generate embedding for the query
        query_embedding = self._simple_embedding(query_text)
        
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results
        )
        
        # Return the documents of the most similar memories.
        return results.get("documents", [[]])[0]
    
    def get_collection_stats(self) -> dict:
        """
        Get statistics about the knowledge base collection.
        """
        try:
            self._ensure_connected()
            if self.collection:
                count = self.collection.count()
                return {
                    "total_memories": count,
                    "collection_name": "ocm_corrections", 
                    "status": "healthy"
                }
        except Exception as e:
            logger.error(f"Failed to get collection stats: {e}")
            return {"status": "error", "error": str(e)}
        
        return {"status": "not_initialized"}
    
    def health_check(self) -> dict:
        """
        Perform a health check of the ChromaDB connection.
        """
        try:
            self._ensure_connected()
            stats = self.get_collection_stats()
            return {
                "chromadb_connection": "healthy",
                "collection_stats": stats,
                "timestamp": time.time()
            }
        except Exception as e:
            return {
                "chromadb_connection": "unhealthy", 
                "error": str(e),
                "timestamp": time.time()
            }

# Create a singleton instance for our app to use.
knowledge_service = KnowledgeBaseService()