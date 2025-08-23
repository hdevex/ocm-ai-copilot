import openpyxl
from .toolbelt import ExcelStructureExtractor
from .llm_service import llm_client
from .knowledge_service import knowledge_service
from ..models import WorksheetMarkingResult
import json
import logging

# Set up basic logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class CellMarkingAgent:
    """
    An agent responsible for analyzing an Excel file and proposing cell markings.
    """
    def __init__(self):
        self.extractor = ExcelStructureExtractor()

    def _get_analysis_prompt(self, excel_structure: str, worksheet_name: str, past_corrections: list[str] = None) -> str:
        """Constructs the precise prompt for the LLM, including the critical marking rules and past corrections."""
        # This prompt is the "brain" of our AI. It has been carefully engineered.
        
        # Include past corrections in the prompt if available
        corrections_context = ""
        if past_corrections:
            corrections_text = "\n".join([f"- {correction}" for correction in past_corrections])
            corrections_context = f"""
**IMPORTANT - LEARN FROM PAST CORRECTIONS:**
The following are corrections from previous analyses. Please consider these lessons:
{corrections_text}

"""
        
        return f"""
You are a precise financial data analyst. Your task is to analyze the provided Excel structure for a worksheet named '{worksheet_name}' and identify cells to be marked with specific colors for a rollforward process.

{corrections_context}**CRITICAL MARKING RULES:**

1.  **GREEN (92D050) - Reference Headers:**
    *   Identify cells that contain the exact text "Actual" or "Budget" and serve as column subheaders.
    *   These are reference points ONLY. Mark them GREEN.

2.  **YELLOW (FFC000) - Data Entry Cells:**
    *   Identify the cells that are the intersection of a data row (e.g., a row with a division name like "Construction") and a data column (columns that have a GREEN "Actual" or "Budget" header above them).
    *   These are cells where new monthly data will be entered. Mark them YELLOW.

3.  **BLUE (00B0F0) - Date Headers:**
    *   Identify header cells containing a period reference like "MARCH 2025" or similar date patterns that need to be updated for the next month. Mark them BLUE.

4.  **IGNORE:**
    *   Completely ignore any columns with a "Variance" header. Do not mark any cells in these columns.
    *   If you are uncertain about a cell, DO NOT mark it. Your output must be 100% accurate based on these rules.

**Worksheet Structure Data:**
{excel_structure}

**Your Output MUST be in this exact JSON format. Do not include any other text or explanations outside of the JSON block.**
```json
{{
  "green_cells": ["G8", "H8"],
  "yellow_cells": ["G10", "G11", "H10", "H11"],
  "blue_cells": ["G5"],
  "analysis_notes": "A brief, one-sentence summary of your analysis."
}}
```
"""

    async def run(self, file_path: str) -> list[WorksheetMarkingResult]:
        """
        Executes the full cell marking process for all worksheets in a file.
        """
        results = []
        try:
            workbook = openpyxl.load_workbook(file_path, read_only=False)
            worksheet_names = workbook.sheetnames
        except Exception as e:
            logger.error(f"Failed to open or read workbook at {file_path}: {e}")
            # Return a single error result if the file can't be opened
            return [WorksheetMarkingResult(
                worksheet_name="N/A", status="error", yellow_cells=[], blue_cells=[], green_cells=[],
                analysis_notes="", error_message=f"Could not open Excel file: {e}"
            )]

        for name in worksheet_names:
            worksheet = workbook[name]
            logger.info(f"Analyzing worksheet: {name}...")
            
            # Step 1: Extract structure using our tool
            structure_text = self.extractor.extract_structure_from_worksheet(worksheet)
            
            # Step 2: Retrieve relevant past corrections from vector database
            past_corrections = []
            try:
                past_corrections = knowledge_service.retrieve_relevant_memories(name, n_results=3)
                if past_corrections:
                    logger.info(f"Found {len(past_corrections)} relevant past corrections for worksheet '{name}'")
            except Exception as e:
                logger.warning(f"Could not retrieve past corrections for worksheet '{name}': {e}")
            
            # Step 3: Construct the prompt with past corrections
            prompt = self._get_analysis_prompt(structure_text, name, past_corrections)
            
            # Step 4: Call the LLM
            llm_result = await llm_client.get_completion(prompt)
            
            if llm_result["status"] == "error":
                results.append(WorksheetMarkingResult(
                    worksheet_name=name, status="error", yellow_cells=[], blue_cells=[], green_cells=[],
                    analysis_notes="", error_message=llm_result["message"]
                ))
                continue

            # Step 5: Parse the LLM's JSON response
            try:
                # The LLM might return the JSON inside a markdown block, so we need to robustly extract it.
                json_response_str = llm_result["data"].split('```json\n')[-1].split('```')[0]
                data = json.loads(json_response_str)
                results.append(WorksheetMarkingResult(
                    worksheet_name=name,
                    status="success",
                    yellow_cells=data.get("yellow_cells", []),
                    blue_cells=data.get("blue_cells", []),
                    green_cells=data.get("green_cells", []),
                    analysis_notes=data.get("analysis_notes", ""),
                ))
            except Exception as e:
                logger.error(f"Failed to parse JSON response for worksheet {name}: {e}")
                results.append(WorksheetMarkingResult(
                    worksheet_name=name, status="error", yellow_cells=[], blue_cells=[], green_cells=[],
                    analysis_notes="", error_message=f"Failed to parse LLM JSON response: {e}"
                ))

        return results

    def store_correction(self, worksheet_name: str, ai_action: str, human_correction: str):
        """
        Store a human correction in the knowledge base for future learning.
        This completes the learning loop by allowing the AI to learn from mistakes.
        """
        try:
            knowledge_service.add_correction_memory(worksheet_name, ai_action, human_correction)
            logger.info(f"Stored correction for worksheet '{worksheet_name}': {ai_action} -> {human_correction}")
        except Exception as e:
            logger.error(f"Failed to store correction for worksheet '{worksheet_name}': {e}")