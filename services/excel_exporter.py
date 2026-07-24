"""Excel export service."""
from typing import Dict
from openpyxl import Workbook
from models import MixedClass


class ExcelExporter:
    """Handles exporting mixed classes to Excel."""

    def __init__(self, school_name: str = "", academic_year: str = ""):
        self.school_name = school_name
        self.academic_year = academic_year

    def export(self, mixed_classes: Dict[str, MixedClass], file_path: str) -> None:
        """Export mixed classes to an Excel file."""
        wb = Workbook()
        wb.remove(wb.active)

        for sheet_name, mixed_class in mixed_classes.items():
            self._create_sheet(wb, mixed_class)

        wb.save(file_path)

    def _create_sheet(self, wb: Workbook, mixed_class: MixedClass) -> None:
        """Create a worksheet for a mixed class."""
        safe_name = self._sanitize_sheet_name(mixed_class.sheet_name)
        ws = wb.create_sheet(title=safe_name)

        # Set tab color
        color_hex = mixed_class.color.replace('#', '')
        ws.sheet_properties.tabColor = color_hex

        # Add headers
        self._add_headers(ws)

        # Add class information
        self._add_class_info(ws, mixed_class)

        # Add student names
        self._add_students(ws, mixed_class)

        # Set right-to-left layout
        ws.sheet_view.rightToLeft = True

    def _sanitize_sheet_name(self, name: str) -> str:
        """Sanitize sheet name to comply with Excel requirements."""
        forbidden_chars = ['/', '\\', '?', '*', '[', ']', ':']
        safe_name = name

        for char in forbidden_chars:
            safe_name = safe_name.replace(char, '-')

        return safe_name[:31]

    def _add_headers(self, ws) -> None:
        """Add page headers."""
        if self.school_name:
            ws.oddHeader.right.text = f"مدرسة {self.school_name}"
            ws.oddHeader.right.font = "Arial,Bold"
            ws.oddHeader.right.size = 14

        if self.academic_year:
            ws.oddHeader.center.text = self.academic_year
            ws.oddHeader.center.font = "Arial,Bold"
            ws.oddHeader.center.size = 14

        ws.oddHeader.left.text = "وكالة الغوث الدولية"
        ws.oddHeader.left.font = "Arial,Bold"
        ws.oddHeader.left.size = 14

    def _add_class_info(self, ws, mixed_class: MixedClass) -> None:
        """Add class information to the worksheet."""
        ws['A1'] = 'اسم القاعة:'
        ws['B1'] = mixed_class.full_name
        ws['A2'] = 'الشعبة الأصلية:'
        ws['B2'] = mixed_class.original_class_info
        ws['A3'] = 'مجموعة القاعة:'
        ws['B3'] = mixed_class.room_group
        ws['A4'] = 'عدد الطلاب:'
        ws['B4'] = mixed_class.student_count
        ws['A5'] = ''
        ws['A6'] = 'الاسم'

    def _add_students(self, ws, mixed_class: MixedClass) -> None:
        """Add student names to the worksheet."""
        for i, student in enumerate(mixed_class.students, start=7):
            ws[f'A{i}'] = student.name
