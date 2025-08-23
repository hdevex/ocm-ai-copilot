from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Dict
from ..services.llm_service import llm_client
from ..services.agent import CellMarkingAgent
from ..services.marker import ExcelCellMarker
from ..services.knowledge_service import knowledge_service
from ..models import MarkFileRequest, MarkFileResponse, WorksheetMarkingResult, CorrectionRequest
import os
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

# APIRouter allows us to organize our endpoints into modular components.
router = APIRouter()

# Initialize the agent for cell marking
agent = CellMarkingAgent()

# Initialize the marker for applying cell colors
marker = ExcelCellMarker()

# Pydantic models provide automatic request validation and serialization.
class PromptRequest(BaseModel):
    prompt: str

# Models are now imported from ..models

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

@router.post("/actions/mark-file", response_model=MarkFileResponse, summary="Analyze and mark an Excel file")
async def mark_excel_file(request: MarkFileRequest):
    """
    Accepts a path to an Excel file, uses the AI to analyze each worksheet,
    and creates a new file with the AI-proposed cell markings.
    """
    # Ensure the source file exists before proceeding.
    if not os.path.exists(request.file_path):
        raise HTTPException(status_code=404, detail=f"Source file not found at: {request.file_path}")

    # Step 1: Run the AI analysis.
    analysis_results = await agent.run(request.file_path)

    # Step 2: Define the output path for the new marked file.
    # We'll place it in a subdirectory and add a timestamp to ensure uniqueness.
    output_dir = "/home/app/marked_files"  # Use container-owned directory instead
    os.makedirs(output_dir, exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    base_name = os.path.basename(request.file_path)
    file_name, file_ext = os.path.splitext(base_name)
    marked_file_name = f"{file_name}_marked_{timestamp}{file_ext}"
    marked_file_path = os.path.join(output_dir, marked_file_name)

    # Step 3: Apply the markings to the new file.
    try:
        marker.create_marked_workbook(request.file_path, marked_file_path, analysis_results)
    except IOError as e:
        raise HTTPException(status_code=500, detail=f"Failed during file I/O: {e}")
        
    return MarkFileResponse(
        source_file_path=request.file_path,
        marked_file_path=marked_file_path, # Return the actual path to the new file
        results=analysis_results
    )


@router.post("/store-correction")
async def store_correction(request: dict):
    """
    Store a human correction for future AI learning.
    This endpoint completes the learning loop by capturing human feedback.
    
    Expected request format:
    {
        "worksheet_name": "Sheet1", 
        "ai_action": "Marked G15 YELLOW",
        "human_correction": "Removed marking, G15 is a sub-total"
    }
    """
    try:
        worksheet_name = request.get("worksheet_name", "")
        ai_action = request.get("ai_action", "")
        human_correction = request.get("human_correction", "")
        
        if not all([worksheet_name, ai_action, human_correction]):
            raise HTTPException(status_code=400, detail="Missing required fields: worksheet_name, ai_action, human_correction")
        
        agent.store_correction(worksheet_name, ai_action, human_correction)
        
        return {
            "status": "success", 
            "message": f"Correction stored for worksheet '{worksheet_name}'",
            "stored_correction": {
                "worksheet_name": worksheet_name,
                "ai_action": ai_action,
                "human_correction": human_correction
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to store correction: {e}")

@router.post("/corrections", status_code=201, summary="Store a human correction")
async def store_correction(request: CorrectionRequest):
    """
    Receives a correction from a human review and stores it in the AI's
    long-term memory (vector database).
    """
    try:
        knowledge_service.add_correction_memory(
            worksheet_name=request.worksheet_name,
            ai_action=request.ai_action,
            human_correction=request.human_correction
        )
        return {"status": "success", "message": "Correction stored in AI memory."}
    except Exception as e:
        # Log the exception for debugging
        logger.error(f"Failed to store correction: {e}")
        raise HTTPException(status_code=500, detail="An error occurred while storing the correction.")

@router.get("/knowledge-health")
async def knowledge_health_check():
    """
    Check the health of the knowledge base and vector database.
    """
    health_data = knowledge_service.health_check()
    
    if health_data.get("chromadb_connection") == "unhealthy":
        raise HTTPException(status_code=503, detail=health_data)
    
    return health_data