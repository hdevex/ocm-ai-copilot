import openpyxl
from openpyxl.worksheet.worksheet import Worksheet
from openpyxl.cell import Cell

class ExcelStructureExtractor:
    """
    A tool to read an Excel worksheet and extract its structure
    in a format optimized for AI analysis.
    """

    def _format_cell_info(self, cell: Cell) -> str | None:
        """Formats a single cell's information into a string."""
        if not cell.value:
            return None

        attributes = []
        if cell.font and cell.font.bold:
            attributes.append("BOLD")
        
        # Check if the cell is part of a merged range
        # Note: merged_cells is not available in read-only mode
        try:
            if hasattr(cell.parent, 'merged_cells'):
                for merged_range in cell.parent.merged_cells.ranges:
                    if cell.coordinate in merged_range:
                        attributes.append(f"MERGED({merged_range.coord})")
                        break # A cell can only be in one merge range
        except AttributeError:
            # Skip merged cell detection in read-only mode
            pass

        # For now, we are not including color info, as the AI's job is to *propose* colors.
        
        value_str = str(cell.value).strip().replace("\n", " ")
        info = f"  {cell.coordinate}: '{value_str}'"
        
        if attributes:
            info += f" [{', '.join(attributes)}]"
        
        return info

    def extract_structure_from_worksheet(self, worksheet: Worksheet) -> str:
        """
        Extracts the structure of a given worksheet to a formatted string.
        """
        lines = [f"WORKSHEET: {worksheet.title}"]
        
        # We iterate through used rows and columns only, for efficiency
        for row in worksheet.iter_rows():
            has_content = any(cell.value for cell in row)
            if not has_content:
                continue # Skip entirely empty rows
            
            row_lines = []
            for cell in row:
                cell_info = self._format_cell_info(cell)
                if cell_info:
                    row_lines.append(cell_info)
            
            if row_lines:
                lines.extend(row_lines)

        return "\n".join(lines)

    def get_worksheet_names(self, file_path: str) -> list[str]:
        """Reads an Excel file and returns a list of its worksheet names."""
        try:
            workbook = openpyxl.load_workbook(file_path, read_only=False) # Changed to False for consistency
            return workbook.sheetnames
        except FileNotFoundError:
            # Handle the error gracefully
            return []