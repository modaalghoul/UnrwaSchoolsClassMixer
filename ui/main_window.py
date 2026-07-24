"""Main application window."""
import sys
from typing import Dict, Optional
from PyQt6.QtWidgets import QMainWindow, QVBoxLayout, QWidget, QMessageBox
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

from models import Student, ClassRoom, MixedClass
from services import ClassMixerService, ExcelExporter, PDFExporter
from workers import ExcelProcessorWorker
from .widgets import (
    FileSelectionWidget,
    ClassesDisplayWidget,
    MixingControlWidget,
    ResultsDisplayWidget,
    ExportWidget
)


class ClassMixerMainWindow(QMainWindow):
    """Main application window for class mixing."""

    def __init__(self):
        super().__init__()
        self.sheets_data: Dict[str, list] = {}
        self.school_name: Optional[str] = None
        self.academic_year: Optional[str] = None
        self.mixed_classes: Dict[str, MixedClass] = {}
        self.mixer_service = ClassMixerService()

        self._init_ui()

    def _init_ui(self):
        """Initialize the user interface."""
        self.setWindowTitle("برنامج خلط الشعب الدراسية")
        self.setGeometry(100, 100, 1250, 750)
        self.setFont(QFont("Segoe UI", 11))

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QVBoxLayout()
        central_widget.setLayout(layout)

        # Create widgets
        self.file_widget = FileSelectionWidget()
        self.file_widget.file_selected.connect(self._on_file_selected)

        self.classes_widget = ClassesDisplayWidget()
        self.mixing_widget = MixingControlWidget()
        self.mixing_widget.mix_requested.connect(self._on_mix_requested)
        self.mixing_widget.reset_requested.connect(self._on_reset_requested)

        self.results_widget = ResultsDisplayWidget()
        self.export_widget = ExportWidget()
        self.export_widget.export_excel_requested.connect(self._on_excel_export_requested)
        self.export_widget.export_pdf_requested.connect(self._on_pdf_export_requested)

        # Add widgets to layout
        layout.addWidget(self.file_widget)
        layout.addWidget(self.classes_widget)
        layout.addWidget(self.mixing_widget)
        layout.addWidget(self.results_widget)
        layout.addWidget(self.export_widget)

    def _on_file_selected(self, file_path: str):
        """Handle file selection."""
        self.file_widget.show_progress(True)

        self.excel_processor = ExcelProcessorWorker(file_path)
        self.excel_processor.progress_updated.connect(self.file_widget.update_progress)
        self.excel_processor.finished.connect(self._on_excel_loaded)
        self.excel_processor.error_occurred.connect(self._on_excel_error)
        self.excel_processor.start()

    def _on_excel_loaded(self, result: dict):
        """Handle successful Excel loading."""
        self.sheets_data = result['sheets_data']
        self.school_name = result['school_name']
        self.academic_year = result['academic_year']

        self.file_widget.show_progress(False)

        if not self.sheets_data:
            QMessageBox.warning(self, "تحذير", "لم يتم العثور على أي شعب صالحة في الملف")
            return

        self.classes_widget.display_classes(self.sheets_data)
        self.mixing_widget.update_class_list(list(self.sheets_data.keys()))

    def _on_excel_error(self, error_message: str):
        """Handle Excel loading error."""
        self.file_widget.show_progress(False)
        QMessageBox.critical(self, "خطأ", error_message)

    def _on_mix_requested(self, class1_name: str, class2_name: str, randomize: bool):
        """Handle class mixing request."""
        if not class1_name or not class2_name:
            QMessageBox.warning(self, "تحذير", "يرجى اختيار شعبتين للخلط")
            return

        if class1_name == class2_name:
            QMessageBox.warning(self, "تحذير", "يرجى اختيار شعبتين مختلفتين")
            return

        # Create ClassRoom objects with Student instances
        class1 = ClassRoom(
            class1_name,
            [Student(name) if isinstance(name, str) else name for name in self.sheets_data[class1_name]]
        )
        
        class2 = ClassRoom(
            class2_name,
            [Student(name) if isinstance(name, str) else name for name in self.sheets_data[class2_name]]
        )

        # Mix classes
        new_mixed_classes = self.mixer_service.mix_two_classes(class1, class2, randomize)
        
        # Accumulate results
        self.mixed_classes.update(new_mixed_classes)
        
        # Display results (add to existing)
        self.results_widget.add_results(new_mixed_classes)
        self.export_widget.enable_export(True)

        QMessageBox.information(
            self, "نجح",
            f"تم خلط الشعبتين {class1_name} و {class2_name} بنجاح!\n"
            f"تم إنشاء 4 أوراق عمل منفصلة"
        )

    def _on_reset_requested(self):
        """Handle reset request."""
        self.mixed_classes.clear()
        self.results_widget.clear()
        self.export_widget.enable_export(False)
        QMessageBox.information(self, "تم", "تم إعادة تعيين نتائج الخلط")

    def _on_export_requested(self, file_path: str):
        """Handle Excel export request."""
        if not self.mixed_classes:
            QMessageBox.warning(self, "تحذير", "لا توجد نتائج لتصديرها")
            return

        try:
            exporter = ExcelExporter(self.school_name or "", self.academic_year or "")
            exporter.export(self.mixed_classes, file_path)

            total_sheets = len(self.mixed_classes)
            total_students = sum(mc.student_count for mc in self.mixed_classes.values())

            QMessageBox.information(
                self, "نجح",
                f"تم حفظ الملف بنجاح في:\n{file_path}\n\n"
                f"إحصائيات:\n"
                f"عدد أوراق العمل: {total_sheets}\n"
                f"إجمالي الطلاب: {total_students}"
            )

        except Exception as e:
            QMessageBox.critical(self, "خطأ", f"فشل في حفظ الملف:\n{str(e)}")

    def _on_excel_export_requested(self, file_path: str):
        """Handle Excel export request."""
        self._on_export_requested(file_path)

    def _on_pdf_export_requested(self, file_path: str, extra_columns: list):
        """Handle PDF export request."""
        if not self.mixed_classes:
            QMessageBox.warning(self, "تحذير", "لا توجد نتائج لتصديرها")
            return

        try:
            exporter = PDFExporter(
                school_name=self.school_name or "",
                academic_year=self.academic_year or "",
                extra_columns=extra_columns
            )
            exporter.export(self.mixed_classes, file_path)

            total_sheets = len(self.mixed_classes)
            total_students = sum(mc.student_count for mc in self.mixed_classes.values())

            QMessageBox.information(
                self, "نجح",
                f"تم حفظ ملف PDF بنجاح في:\n{file_path}\n\n"
                f"إحصائيات:\n"
                f"عدد الصفحات: {total_sheets}\n"
                f"إجمالي الطلاب: {total_students}\n"
                f"عدد الأعمدة الإضافية للايام وتحتها التاريخ: {len(extra_columns)}"
            )

        except ImportError as e:
            QMessageBox.critical(
                self, "خطأ",
                f"مكتبات PDF غير مثبتة. يرجى تثبيت:\n"
                f"pip install reportlab arabic-reshaper python-bidi\n\n"
                f"تفاصيل الخطأ: {str(e)}"
            )
        except Exception as e:
            QMessageBox.critical(self, "خطأ", f"فشل في حفظ الملف:\n{str(e)}")
