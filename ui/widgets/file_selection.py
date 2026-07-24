"""File selection widget."""
from PyQt6.QtWidgets import (QGroupBox, QHBoxLayout, QVBoxLayout, QLabel,
                            QPushButton, QFileDialog, QProgressBar)
from PyQt6.QtCore import pyqtSignal


class FileSelectionWidget(QGroupBox):
    """Widget for selecting Excel files."""

    file_selected = pyqtSignal(str)

    def __init__(self):
        super().__init__("اختيار ملف Excel")
        self._init_ui()

    def _init_ui(self):
        """Initialize the UI."""
        main_layout = QVBoxLayout()

        # File selection row
        file_layout = QHBoxLayout()

        self.file_path_label = QLabel("لم يتم اختيار ملف")
        self.file_path_label.setStyleSheet(
            "QLabel { background-color: #f0f0f0; color: #000; padding: 5px; border: 1px solid #ccc; }"
        )

        browse_btn = QPushButton("اختيار ملف Excel")
        browse_btn.clicked.connect(self._browse_file)
        browse_btn.setStyleSheet(
            "QPushButton { background-color: #4CAF50; color: white; padding: 8px; }"
        )

        file_layout.addWidget(QLabel("مسار الملف:"))
        file_layout.addWidget(self.file_path_label, 1)
        file_layout.addWidget(browse_btn)

        main_layout.addLayout(file_layout)

        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        main_layout.addWidget(self.progress_bar)

        self.setLayout(main_layout)

    def _browse_file(self):
        """Open file dialog to select Excel file."""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "اختيار ملف Excel",
            "",
            "Excel Files (*.xls *.xlsx)"
        )

        if file_path:
            self.file_path_label.setText(file_path)
            self.file_selected.emit(file_path)

    def show_progress(self, visible: bool):
        """Show or hide the progress bar."""
        self.progress_bar.setVisible(visible)
        if not visible:
            self.progress_bar.setValue(0)

    def update_progress(self, value: int):
        """Update progress bar value."""
        self.progress_bar.setValue(value)
