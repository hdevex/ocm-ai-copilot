import chromadb
from chromadb.utils import embedding_functions
import uuid

class KnowledgeBaseService:
    """
    Manages the AI's long-term memory using a ChromaDB vector store.
    """
    def __init__(self, host="vector-db", port=8000):
        self.host = host
        self.port = port
        self.client = None
        self.embedding_function = None
        self.collection = None
    
    def _ensure_connected(self):
        """Lazy initialization of ChromaDB client and collection."""
        if self.client is None:
            try:
                # The client connects to the ChromaDB container using its service name.
                self.client = chromadb.HttpClient(host=self.host, port=self.port)
                
                # For initial testing, use no embedding function - ChromaDB will use its default
                self.embedding_function = None
                
                # Get or create a "collection" which is like a table in a traditional DB.
                self.collection = self.client.get_or_create_collection(
                    name="ocm_corrections"
                )
            except Exception as e:
                print(f"Failed to initialize ChromaDB: {e}")
                raise

    def add_correction_memory(self, worksheet_name: str, ai_action: str, human_correction: str):
        """
        Creates and stores a "memory" of a human correction.
        """
        self._ensure_connected()
        
        if self.collection is None:
            raise RuntimeError("ChromaDB collection not initialized")
        
        # The document we want to embed is the description of the AI's mistake.
        document_text = f"For worksheet '{worksheet_name}', the AI suggested: '{ai_action}'. The human corrected it to: '{human_correction}'."
        
        self.collection.add(
            documents=[document_text],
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
        
        results = self.collection.query(
            query_texts=[query_text],
            n_results=n_results
        )
        
        # Return the documents of the most similar memories.
        return results.get("documents", [[]])[0]

# Create a singleton instance for our app to use.
knowledge_service = KnowledgeBaseService()