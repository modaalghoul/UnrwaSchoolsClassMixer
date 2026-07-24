"""Background worker for Excel processing."""
from PyQt6.QtCore import QThread, pyqtSignal
from services import ExcelReader


class ExcelProcessorWorker(QThread):
    """Background thread for processing Excel files."""

    progress_updated = pyqtSignal(int)
    finished = pyqtSignal(dict)
    error_occurred = pyqtSignal(str)

    def __init__(self, file_path: str):
        super().__init__()
        self.file_path = file_path

    def run(self):
        """Process the Excel file in a background thread."""
        try:
            reader = ExcelReader(self.file_path)

            # Extract school info
            self.progress_updated.emit(20)
            school_name, academic_year = reader.extract_school_info()

            # Read all sheets
            self.progress_updated.emit(50)
            sheets_data = reader.read_all_sheets()

            self.progress_updated.emit(100)

            result = {
                'school_name': school_name,
                'academic_year': academic_year,
                'sheets_data': sheets_data
            }

            self.finished.emit(result)

        except Exception as e:
            self.error_occurred.emit(f"خطأ في قراءة الملف: {str(e)}")
