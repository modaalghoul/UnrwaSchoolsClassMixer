"""PDF export service."""
from typing import Dict, List, Union, Any
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
import os


class PDFExporter:
    """Handles exporting mixed classes to PDF with each class on a separate page."""

    def __init__(self, school_name: str = "", academic_year: str = "", extra_columns: List = None):
        self.school_name = school_name
        self.academic_year = academic_year
        self.extra_columns = extra_columns or []  # قائمة من tuples (سطر1, سطر2)
        self.page_width, self.page_height = A4
        self.margin = 1 * cm  # هوامش أقل
        self.line_height = 0.8 * cm
        
        # محاولة تحميل خط عربي
        self.arabic_font = self._setup_arabic_font()

    def _setup_arabic_font(self) -> str:
        """Setup Arabic font for PDF."""
        try:
            font_paths = [
                'C:/Windows/Fonts/arial.ttf',
                'C:/Windows/Fonts/tahoma.ttf',
                'C:/Windows/Fonts/calibri.ttf',
            ]
            
            for font_path in font_paths:
                if os.path.exists(font_path):
                    pdfmetrics.registerFont(TTFont('Arabic', font_path))
                    return 'Arabic'
            
            return 'Helvetica'
        except Exception:
            return 'Helvetica'

    def _normalize_sheet_data(self, sheet_data: Union[Dict, Any]) -> Dict:
        """
        Normalize sheet data to work with both dict and MixedClass formats.
        
        Accepts:
        - Dict format: {'students': [...], 'full_name': str, 'original_class_info': str, 'color': str}
        - MixedClass objects: Has .students, .full_name, .original_class_info, .color attributes
        """
        # Check if it's a MixedClass object (has attributes) or dict
        if isinstance(sheet_data, dict):
            return {
                'students': sheet_data.get('students', []),
                'full_name': sheet_data.get('full_name', ''),
                'original_class_info': sheet_data.get('original_class_info') or sheet_data.get('original_classes', ''),
                'color': sheet_data.get('color', '#FFFFFF'),
            }
        else:
            # Assume it's a MixedClass object with attributes
            return {
                'students': getattr(sheet_data, 'students', []),
                'full_name': getattr(sheet_data, 'full_name', ''),
                'original_class_info': getattr(sheet_data, 'original_class_info', ''),
                'color': getattr(sheet_data, 'color', '#FFFFFF'),
            }

    def export(self, mixed_classes: Dict, file_path: str) -> None:
        """Export mixed classes to a PDF file with each class on a separate page."""
        c = canvas.Canvas(file_path, pagesize=A4)
        
        for i, (sheet_name, sheet_data) in enumerate(mixed_classes.items()):
            if i > 0:
                c.showPage()
            
            # Normalize data to work with both dict and MixedClass formats
            normalized_data = self._normalize_sheet_data(sheet_data)
            self._create_page(c, normalized_data)
        
        c.save()

    def _create_page(self, c: canvas.Canvas, sheet_data: Dict) -> None:
        """Create a page for a mixed class."""
        from arabic_reshaper import reshape
        from bidi.algorithm import get_display
        
        y_position = self.page_height - self.margin - 30
        
        # رسم الرأس
        c.setFont(self.arabic_font, 14)
        c.setFillColor(HexColor('#000000'))
        
        # وكالة الغوث (يسار)
        unrwa_text = get_display(reshape('وكالة الغوث الدولية'))
        c.drawString(self.margin, y_position, unrwa_text)
        
        # العام الدراسي (وسط)
        if self.academic_year:
            year_text = get_display(reshape(self.academic_year))
            text_width = c.stringWidth(year_text, self.arabic_font, 14)
            c.drawString((self.page_width - text_width) / 2, y_position, year_text)
        
        # اسم المدرسة (يمين)
        if self.school_name:
            school_text = get_display(reshape(f'مدرسة {self.school_name}'))
            text_width = c.stringWidth(school_text, self.arabic_font, 14)
            c.drawString(self.page_width - self.margin - text_width, y_position, school_text)
        
        y_position -= self.line_height * 0.8
        
        # خط فاصل
        c.setStrokeColor(HexColor('#000000'))
        c.setLineWidth(1)
        c.line(self.margin, y_position, self.page_width - self.margin, y_position)
        y_position -= self.line_height * 1
        
        # اسم القاعة بخط كبير
        c.setFont(self.arabic_font, 18)
        c.setFillColor(HexColor('#000000'))
        room_name_text = get_display(reshape(sheet_data['full_name']))
        text_width = c.stringWidth(room_name_text, self.arabic_font, 18)
        c.drawString((self.page_width - text_width) / 2, y_position, room_name_text)
        y_position -= self.line_height * 1
        
        # معلومات إضافية بخط أصغر
        c.setFont(self.arabic_font, 12)
        info_text = get_display(reshape(f"الشعبة الأصلية: {sheet_data['original_class_info']} | عدد الطلاب: {len(sheet_data['students'])}"))
        text_width = c.stringWidth(info_text, self.arabic_font, 10)
        c.drawString((self.page_width - text_width) / 2, y_position, info_text)
        y_position -= self.line_height * 0.7
        
        # رسم جدول الطلاب
        self._draw_students_table(c, sheet_data['students'], y_position, sheet_data['color'])

    def _draw_students_table(self, c: canvas.Canvas, students: List, y_position: float, bg_color: str) -> None:
        from arabic_reshaper import reshape
        from bidi.algorithm import get_display
        
        table_width = self.page_width - 2 * self.margin
        num_col_width = table_width * 0.05
        name_col_width = table_width * 0.36
        extra_col_width = (table_width * 0.59) / len(self.extra_columns) if self.extra_columns else 0
        if not self.extra_columns:
            name_col_width = table_width * 0.95
        
        row_height = 0.7 * cm
        header_row_height = 1.2 * cm
        
        # Draw the header
        self._draw_table_header(c, y_position, table_width, num_col_width, name_col_width, extra_col_width, row_height)
        y_position -= header_row_height
        
        # Always exactly 27 student rows; pad with empty strings if needed
        TOTAL_ROWS = 27
        all_rows = list(students) + [''] * max(0, TOTAL_ROWS - len(students))
        all_rows = all_rows[:TOTAL_ROWS]  # cap at 27
        
        c.setFont(self.arabic_font, 11)
        
        for idx, student_name in enumerate(all_rows, 1):
            # Page break check
            if y_position - row_height < self.margin + 2 * cm:
                c.showPage()
                y_position = self.page_height - self.margin - 3 * cm
                self._draw_table_header(c, y_position, table_width, num_col_width,
                                        name_col_width, extra_col_width, row_height)
                y_position -= header_row_height
                c.setFont(self.arabic_font, 11)

            # Alternating row background
            if idx % 2 == 0:
                c.setFillColor(HexColor('#ECF0F1'))
            else:
                c.setFillColor(HexColor('#FFFFFF'))
            c.rect(self.margin, y_position - row_height, table_width, row_height, fill=1, stroke=0)
            c.setStrokeColor(HexColor('#BDC3C7'))
            c.setLineWidth(0.5)
            c.rect(self.margin, y_position - row_height, table_width, row_height, fill=0, stroke=1)

            c.setFillColor(HexColor('#000000'))
            x_pos = self.page_width - self.margin

            # Row number
            num_text = str(idx)
            text_width = c.stringWidth(num_text, self.arabic_font, 11)
            c.drawString(x_pos - num_col_width + (num_col_width - text_width) / 2,
                         y_position - row_height + 0.25 * cm, num_text)
            c.setStrokeColor(HexColor('#BDC3C7'))
            c.line(x_pos - num_col_width, y_position - row_height, x_pos - num_col_width, y_position)
            x_pos -= num_col_width

            # Student name (right-aligned)
            name_to_display = str(student_name) if student_name else ''
            if name_to_display:
                try:
                    student_text = get_display(reshape(name_to_display))
                except Exception:
                    student_text = name_to_display
                text_width = c.stringWidth(student_text, self.arabic_font, 11)
                c.drawString(x_pos - text_width - 0.2 * cm,
                             y_position - row_height + 0.25 * cm, student_text)
            c.line(x_pos - name_col_width, y_position - row_height, x_pos - name_col_width, y_position)
            x_pos -= name_col_width

            # Extra columns (empty cells)
            for _ in self.extra_columns:
                c.line(x_pos - extra_col_width, y_position - row_height, x_pos - extra_col_width, y_position)
                x_pos -= extra_col_width
            
            y_position -= row_height

        # ── Two footer rows: teacher name & signature ──
        footer_labels = ['اسم المعلم المراقب', 'توقيع المعلم']
        footer_row_height = 0.85 * cm

        for label in footer_labels:
            # Page break check
            if y_position - footer_row_height < self.margin + 2 * cm:
                c.showPage()
                y_position = self.page_height - self.margin - 3 * cm

            # Distinct background for footer rows
            c.setFillColor(HexColor('#D5E8D4'))
            c.rect(self.margin, y_position - footer_row_height, table_width, footer_row_height, fill=1, stroke=0)
            c.setStrokeColor(HexColor('#82B366'))
            c.setLineWidth(1)
            c.rect(self.margin, y_position - footer_row_height, table_width, footer_row_height, fill=0, stroke=1)

            c.setFillColor(HexColor('#000000'))
            x_pos = self.page_width - self.margin

            # Number cell — empty (no number)
            c.setStrokeColor(HexColor('#82B366'))
            c.line(x_pos - num_col_width, y_position - footer_row_height, x_pos - num_col_width, y_position)
            x_pos -= num_col_width

            # Label text (right-aligned)
            c.setFont(self.arabic_font, 11)
            try:
                label_text = get_display(reshape(label))
            except Exception:
                label_text = label
            text_width = c.stringWidth(label_text, self.arabic_font, 11)
            c.drawString(x_pos - text_width - 0.2 * cm,
                         y_position - footer_row_height + 0.3 * cm, label_text)
            c.line(x_pos - name_col_width, y_position - footer_row_height, x_pos - name_col_width, y_position)
            x_pos -= name_col_width

            # Extra columns (empty)
            for _ in self.extra_columns:
                c.line(x_pos - extra_col_width, y_position - footer_row_height, x_pos - extra_col_width, y_position)
                x_pos -= extra_col_width

            y_position -= footer_row_height

    def _draw_table_header(self, c: canvas.Canvas, y_position: float, table_width: float,
                          num_col_width: float, name_col_width: float, 
                          extra_col_width: float, row_height: float) -> None:

        """رسم رأس الجدول"""
        from arabic_reshaper import reshape
        from bidi.algorithm import get_display
        
        header_row_height = 1.2 * cm  # ارتفاع أكبر لصف العناوين
        
        c.setFont(self.arabic_font, 12)
        c.setFillColor(HexColor('#788694'))
        c.rect(self.margin, y_position - header_row_height, table_width, header_row_height, fill=1, stroke=1)
        
        c.setFillColor(HexColor('#FFFFFF'))
        x_pos = self.page_width - self.margin
        
        # الرقم
        header_text = get_display(reshape('الرقم'))
        text_width = c.stringWidth(header_text, self.arabic_font, 12)
        c.drawString(x_pos - num_col_width + (num_col_width - text_width) / 2, 
                    y_position - header_row_height / 2 - 0.15 * cm, header_text)
        c.setStrokeColor(HexColor('#FFFFFF'))
        c.setLineWidth(1)
        c.line(x_pos - num_col_width, y_position - header_row_height, x_pos - num_col_width, y_position)
        x_pos -= num_col_width
        
        # الاسم
        header_text = get_display(reshape('اسم الطالب'))
        text_width = c.stringWidth(header_text, self.arabic_font, 12)
        c.drawString(x_pos - name_col_width + (name_col_width - text_width) / 2, 
                    y_position - header_row_height / 2 - 0.15 * cm, header_text)
        c.line(x_pos - name_col_width, y_position - header_row_height, x_pos - name_col_width, y_position)
        x_pos -= name_col_width
        
        # الأعمدة الإضافية (سطرين)
        c.setFont(self.arabic_font, 10)
        for col_name in self.extra_columns:
            line1, line2 = col_name if isinstance(col_name, tuple) else (col_name, "")
            
            # السطر الأول
            if line1:
                header_text = get_display(reshape(line1))
                text_width = c.stringWidth(header_text, self.arabic_font, 10)
                c.drawString(x_pos - extra_col_width + (extra_col_width - text_width) / 2, 
                            y_position - header_row_height / 3, header_text)
            
            # السطر الثاني
            if line2:
                header_text = get_display(reshape(line2))
                text_width = c.stringWidth(header_text, self.arabic_font, 10)
                c.drawString(x_pos - extra_col_width + (extra_col_width - text_width) / 2, 
                            y_position - 2 * header_row_height / 3, header_text)
            
            c.line(x_pos - extra_col_width, y_position - header_row_height, x_pos - extra_col_width, y_position)
            x_pos -= extra_col_width

