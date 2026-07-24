"""Excel file reading service."""
from typing import Dict, List, Optional
import pandas as pd

from utils import format_class_display_name


class ExcelReader:
    """Handles reading and parsing Excel files."""

    def __init__(self, file_path: str):
        self.file_path = file_path

    def read_all_sheets(self) -> Dict[str, List[str]]:
        """Read all sheets and extract student names."""
        xls = pd.ExcelFile(self.file_path)
        sheets_data = {}

        for sheet_name in xls.sheet_names:
            df = pd.read_excel(self.file_path, sheet_name=sheet_name, header=None)
            names = self._extract_names_from_sheet(df)
            if names:
                formatted_sheet_name = format_class_display_name(sheet_name.strip())
                sheets_data[formatted_sheet_name] = names

        return sheets_data

    def extract_school_info(self) -> tuple[str, str]:
        """Extract school name and academic year from the first sheet."""
        xls = pd.ExcelFile(self.file_path)
        if not xls.sheet_names:
            return "", ""

        df = pd.read_excel(self.file_path, sheet_name=xls.sheet_names[0], header=None)
        school_name = self._extract_school_name(df)
        academic_year = self._extract_academic_year(df)

        return school_name, academic_year

    def _extract_names_from_sheet(self, df: pd.DataFrame) -> List[str]:
        """Extract student names from a dataframe."""
        name_col, start_row = self._find_name_column(df)

        if name_col is None or start_row is None:
            return []

        names = []
        for row_idx in range(start_row, len(df)):
            name = df.iloc[row_idx, name_col]
            if pd.notna(name) and str(name).strip():
                names.append(str(name).strip())
            else:
                break

        return names

    def _find_name_column(self, df: pd.DataFrame) -> tuple[Optional[int], Optional[int]]:
        """Find the column containing student names."""
        name_keywords = ['الاسم', 'اسم', 'name', 'الأسماء']

        for row_idx in range(len(df)):
            for col_idx in range(len(df.columns)):
                cell_value = df.iloc[row_idx, col_idx]
                if pd.notna(cell_value) and str(cell_value).strip().lower() in name_keywords:
                    return col_idx, row_idx + 1

        return None, None

    def _extract_school_name(self, df: pd.DataFrame) -> str:
        """Extract school name from dataframe."""
        for row_idx in range(len(df)):
            for col_idx in range(len(df.columns)):
                cell_value = df.iloc[row_idx, col_idx]
                if pd.notna(cell_value):
                    cell_text = str(cell_value).strip()
                    if "المدرسة :" in cell_text or "المدرسة:" in cell_text:
                        return self._parse_school_name(cell_text)
        return ""

    def _parse_school_name(self, text: str) -> str:
        """Parse school name from text."""
        if "المدرسة :" in text:
            start_idx = text.find("المدرسة :") + len("المدرسة :")
        else:
            start_idx = text.find("المدرسة:") + len("المدرسة:")

        remaining_text = text[start_idx:].strip()

        if "الصف" in remaining_text:
            end_idx = remaining_text.find("الصف")
            return remaining_text[:end_idx].strip()

        return remaining_text

    def _extract_academic_year(self, df: pd.DataFrame) -> str:
        """Extract academic year from dataframe."""
        for row_idx in range(len(df)):
            for col_idx in range(len(df.columns)):
                cell_value = df.iloc[row_idx, col_idx]
                if pd.notna(cell_value):
                    cell_text = str(cell_value).strip()
                    if "للعام الدراسي" in cell_text:
                        start_idx = cell_text.find("للعام الدراسي") + len("للعام الدراسي")
                        return cell_text[start_idx:].strip()
        return ""
