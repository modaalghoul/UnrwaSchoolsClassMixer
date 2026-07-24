"""Results display widget."""
from typing import Dict
from PyQt6.QtWidgets import QGroupBox, QVBoxLayout, QTableWidget, QTableWidgetItem, QHeaderView
from PyQt6.QtGui import QColor
from models import MixedClass


class ResultsDisplayWidget(QGroupBox):
    """Widget for displaying mixing results."""

    def __init__(self):
        super().__init__("نتائج الخلط")
        self._init_ui()

    def _init_ui(self):
        """Initialize the UI."""
        layout = QVBoxLayout()

        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels([
            "اسم ورقة العمل", "الشعبة الأصلية", "عدد الطلاب", "مجموعة القاعة"
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        layout.addWidget(self.table)
        self.setLayout(layout)

    def display_results(self, mixed_classes: Dict[str, MixedClass]):
        """Display mixing results in the table (replaces existing results)."""
        self.table.setRowCount(len(mixed_classes))

        for i, mixed_class in enumerate(mixed_classes.values()):
            self._add_row(i, mixed_class)

    def add_results(self, mixed_classes: Dict[str, MixedClass]):
        """Add mixing results to the table (accumulates with existing results)."""
        start_row = self.table.rowCount()
        self.table.setRowCount(start_row + len(mixed_classes))

        for i, mixed_class in enumerate(mixed_classes.values()):
            self._add_row(start_row + i, mixed_class)

    def _add_row(self, row_index: int, mixed_class: MixedClass):
        """Add a single row to the table."""
        color = QColor(mixed_class.color)
        text_color = QColor("black")

        # Sheet name
        item1 = QTableWidgetItem(mixed_class.full_name)
        item1.setBackground(color)
        item1.setForeground(text_color)
        self.table.setItem(row_index, 0, item1)

        # Original class
        item2 = QTableWidgetItem(mixed_class.original_class_info)
        item2.setBackground(color)
        item2.setForeground(text_color)
        self.table.setItem(row_index, 1, item2)

        # Student count
        item3 = QTableWidgetItem(str(mixed_class.student_count))
        item3.setBackground(color)
        item3.setForeground(text_color)
        self.table.setItem(row_index, 2, item3)

        # Room group
        item4 = QTableWidgetItem(mixed_class.room_group)
        item4.setBackground(color)
        item4.setForeground(text_color)
        self.table.setItem(row_index, 3, item4)

    def clear(self):
        """Clear the results table."""
        self.table.setRowCount(0)
