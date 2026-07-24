"""Export widget."""
from PyQt6.QtWidgets import QGroupBox, QHBoxLayout, QPushButton, QFileDialog, QSpinBox, QLabel, QVBoxLayout, QLineEdit
from PyQt6.QtCore import pyqtSignal


class ExportWidget(QGroupBox):
    """Widget for exporting results."""

    export_excel_requested = pyqtSignal(str)
    export_pdf_requested = pyqtSignal(str, list)  # file_path, extra_columns

    def __init__(self):
        super().__init__("التصدير")
        self.extra_columns = []
        self._init_ui()

    def _init_ui(self):
        """Initialize the UI."""
        main_layout = QVBoxLayout()

        # PDF settings section
        pdf_settings_layout = QHBoxLayout()
        pdf_settings_layout.addWidget(QLabel(" عدد الأعمدة الإضافية للايام وتحتها التاريخ:"))
        
        self.extra_columns_spinbox = QSpinBox()
        self.extra_columns_spinbox.setMinimum(0)
        self.extra_columns_spinbox.setMaximum(10)
        self.extra_columns_spinbox.setFixedWidth(100)
        self.extra_columns_spinbox.setValue(0)
        self.extra_columns_spinbox.valueChanged.connect(self._update_column_inputs)
        pdf_settings_layout.addWidget(self.extra_columns_spinbox)
        pdf_settings_layout.addStretch()
        main_layout.addLayout(pdf_settings_layout)

        # Column names section
        self.columns_layout = QHBoxLayout()
        main_layout.addLayout(self.columns_layout)

        # Export buttons
        buttons_layout = QHBoxLayout()

        self.export_excel_btn = QPushButton("تصدير إلى Excel")
        self.export_excel_btn.clicked.connect(self._on_excel_export_clicked)
        self.export_excel_btn.setStyleSheet(
            "QPushButton { background-color: #4CAF50; color: white; padding: 10px; font-weight: bold; }"
        )
        self.export_excel_btn.setEnabled(False)

        self.export_pdf_btn = QPushButton("تصدير إلى PDF")
        self.export_pdf_btn.clicked.connect(self._on_pdf_export_clicked)
        self.export_pdf_btn.setStyleSheet(
            "QPushButton { background-color: #2196F3; color: white; padding: 10px; font-weight: bold; }"
        )
        self.export_pdf_btn.setEnabled(False)

        buttons_layout.addWidget(self.export_excel_btn)
        buttons_layout.addWidget(self.export_pdf_btn)
        buttons_layout.addStretch()

        main_layout.addLayout(buttons_layout)
        self.setLayout(main_layout)

    def _update_column_inputs(self):
        """Update column name input fields."""
        # Clear old fields
        while self.columns_layout.count():
            child = self.columns_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

        num_columns = self.extra_columns_spinbox.value()
        self.column_name_inputs = []

        if num_columns > 0:
            self.columns_layout.addWidget(QLabel("أسماء الأعمدة (سطرين لكل عمود):"))

            for i in range(num_columns):
                col_layout = QVBoxLayout()

                line_edit1 = QLineEdit()
                line_edit1.setPlaceholderText(f"عمود {i + 1} - السطر الأول")
                line_edit1.setMaximumWidth(150)
                col_layout.addWidget(line_edit1)

                line_edit2 = QLineEdit()
                line_edit2.setPlaceholderText(f"عمود {i + 1} - السطر الثاني")
                line_edit2.setMaximumWidth(150)
                col_layout.addWidget(line_edit2)

                self.column_name_inputs.append((line_edit1, line_edit2))
                self.columns_layout.addLayout(col_layout)

            self.columns_layout.addStretch()

    def _get_extra_columns(self) -> list:
        """Get extra columns from input fields."""
        extra_columns = []
        if hasattr(self, 'column_name_inputs'):
            for line_edit1, line_edit2 in self.column_name_inputs:
                line1 = line_edit1.text().strip()
                line2 = line_edit2.text().strip()
                
                if not line1 and not line2:
                    col_name = (f"عمود {len(extra_columns) + 1}", "")
                else:
                    col_name = (line1 or "", line2 or "")
                
                extra_columns.append(col_name)
        return extra_columns

    def _on_excel_export_clicked(self):
        """Handle Excel export button click."""
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "حفظ ملف النتائج",
            "mixed_classes.xlsx",
            "Excel Files (*.xlsx)"
        )

        if file_path:
            self.export_excel_requested.emit(file_path)

    def _on_pdf_export_clicked(self):
        """Handle PDF export button click."""
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "حفظ ملف PDF",
            "mixed_classes.pdf",
            "PDF Files (*.pdf)"
        )

        if file_path:
            extra_columns = self._get_extra_columns()
            self.export_pdf_requested.emit(file_path, extra_columns)

    def enable_export(self, enabled: bool):
        """Enable or disable the export buttons."""
        self.export_excel_btn.setEnabled(enabled)
        self.export_pdf_btn.setEnabled(enabled)
