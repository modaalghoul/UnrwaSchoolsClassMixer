"""Classes display widget."""
from typing import Dict, List
from PyQt6.QtWidgets import QGroupBox, QVBoxLayout, QTableWidget, QTableWidgetItem, QHeaderView


class ClassesDisplayWidget(QGroupBox):
    """Widget for displaying available classes."""

    def __init__(self):
        super().__init__("الشعب المتاحة")
        self._init_ui()

    def _init_ui(self):
        """Initialize the UI."""
        layout = QVBoxLayout()

        self.table = QTableWidget()
        self.table.setColumnCount(2)
        self.table.setHorizontalHeaderLabels(["اسم الشعبة", "عدد الطلاب"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        layout.addWidget(self.table)
        self.setLayout(layout)

    def display_classes(self, classes_data: Dict[str, List[str]]):
        """Display classes in the table."""
        self.table.setRowCount(len(classes_data))

        for i, (class_name, students) in enumerate(classes_data.items()):
            self.table.setItem(i, 0, QTableWidgetItem(class_name))
            self.table.setItem(i, 1, QTableWidgetItem(str(len(students))))
