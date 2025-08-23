from pydantic import BaseModel
from typing import List

class MarkFileRequest(BaseModel):
    file_path: str

class WorksheetMarkingResult(BaseModel):
    worksheet_name: str
    status: str
    yellow_cells: List[str]
    blue_cells: List[str]
    green_cells: List[str]
    analysis_notes: str
    error_message: str | None = None

class MarkFileResponse(BaseModel):
    source_file_path: str
    marked_file_path: str
    results: List[WorksheetMarkingResult]

class CorrectionRequest(BaseModel):
    worksheet_name: str
    ai_action: str
    human_correction: str