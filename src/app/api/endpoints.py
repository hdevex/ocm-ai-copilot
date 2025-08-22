from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from ..services.llm_service import llm_client

# APIRouter allows us to organize our endpoints into modular components.
router = APIRouter()

# Pydantic models provide automatic request validation and serialization.
class PromptRequest(BaseModel):
    prompt: str

@router.get("/health", summary="Check service health")
async def health_check():
    """A simple health check endpoint to confirm the service is running."""
    return {"status": "ok"}

@router.get("/test-connection", summary="Test connection to LM Studio")
async def test_llm_connection():
    """
    Endpoint to test connectivity with the LM Studio server.
    This is crucial for diagnostics.
    """
    result = await llm_client.test_connection()
    if result["status"] == "error":
        # Propagate service-level errors as proper HTTP exceptions.
        raise HTTPException(status_code=500, detail=result["message"])
    return result

@router.post("/prompt", summary="Send a prompt to the LLM")
async def get_llm_response(request: PromptRequest):
    """
    Main endpoint to send a prompt to the LLM and get a response.
    """
    result = await llm_client.get_completion(request.prompt)
    if result["status"] == "error":
        raise HTTPException(status_code=500, detail=result["message"])
    return {"response": result["data"]}