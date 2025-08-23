from openpyxl import load_workbook
from openpyxl.styles import PatternFill
from openpyxl.cell import Cell
from ..models import WorksheetMarkingResult  # Import from our new shared models file
import os
import shutil
import logging

logger = logging.getLogger(__name__)

class ExcelCellMarker:
    """
    A tool to apply color markings to an Excel file based on an analysis report.
    """

    COLORS = {
        'yellow': PatternFill(start_color='FFC000', end_color='FFC000', fill_type="solid"),
        'blue': PatternFill(start_color='00B0F0', end_color='00B0F0', fill_type="solid"),
        'green': PatternFill(start_color='92D050', end_color='92D050', fill_type="solid")
    }

    def _color_cell(self, cell: Cell, color_name: str):
        """Applies a pre-defined PatternFill to a cell."""
        if color_name in self.COLORS:
            cell.fill = self.COLORS[color_name]

    def create_marked_workbook(self, source_path: str, marked_path: str, results: list[WorksheetMarkingResult]) -> str:
        """
        Creates a new, marked copy of the source workbook.
        """
        try:
            # First, create a safe copy of the original file to work on.
            shutil.copy(source_path, marked_path)
            
            # Now, open the copy to apply the markings.
            workbook = load_workbook(marked_path)
        except Exception as e:
            logger.error(f"Failed to copy or open workbook: {e}")
            raise IOError(f"Failed to copy or open workbook for marking: {e}")

        for result in results:
            if result.status == 'success' and result.worksheet_name in workbook.sheetnames:
                worksheet = workbook[result.worksheet_name]
                
                for cell_ref in result.yellow_cells:
                    self._color_cell(worksheet[cell_ref], 'yellow')
                
                for cell_ref in result.blue_cells:
                    self._color_cell(worksheet[cell_ref], 'blue')
                
                for cell_ref in result.green_cells:
                    self._color_cell(worksheet[cell_ref], 'green')
        
        try:
            workbook.save(marked_path)
            logger.info(f"Successfully saved marked workbook to: {marked_path}")
            return marked_path
        except Exception as e:
            logger.error(f"Failed to save marked workbook: {e}")
            raise IOError(f"Failed to save marked workbook: {e}")