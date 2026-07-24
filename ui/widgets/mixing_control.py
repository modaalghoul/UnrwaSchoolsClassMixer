"""Mixing control widget."""
from typing import List
from PyQt6.QtWidgets import (QGroupBox, QVBoxLayout, QHBoxLayout, QLabel,
                            QComboBox, QPushButton, QCheckBox)
from PyQt6.QtCore import pyqtSignal


class MixingControlWidget(QGroupBox):
    """Widget for controlling class mixing."""

    mix_requested = pyqtSignal(str, str, bool)
    reset_requested = pyqtSignal()

    def __init__(self):
        super().__init__("إعدادات الخلط")
        self._init_ui()

    def _init_ui(self):
        """Initialize the UI."""
        layout = QVBoxLayout()

        # Class selection row
        selection_layout = QHBoxLayout()

        selection_layout.addWidget(QLabel("الشعبة الأولى:"))
        self.class1_combo = QComboBox()
        selection_layout.addWidget(self.class1_combo)

        selection_layout.addWidget(QLabel("الشعبة الثانية:"))
        self.class2_combo = QComboBox()
        selection_layout.addWidget(self.class2_combo)

        # Random mix checkbox
        self.random_checkbox = QCheckBox("خلط عشوائي")
        self.random_checkbox.setChecked(False)
        selection_layout.addWidget(self.random_checkbox)

        # Mix button
        mix_btn = QPushButton("خلط الشعبتين")
        mix_btn.clicked.connect(self._on_mix_clicked)
        mix_btn.setStyleSheet(
            "QPushButton { background-color: #2196F3; color: white; padding: 10px; font-weight: bold; }"
        )
        selection_layout.addWidget(mix_btn)

        # Reset button
        reset_btn = QPushButton("إعادة تعيين")
        reset_btn.clicked.connect(self.reset_requested.emit)
        reset_btn.setStyleSheet(
            "QPushButton { background-color: #FF9800; color: white; padding: 10px; }"
        )
        selection_layout.addWidget(reset_btn)

        layout.addLayout(selection_layout)
        self.setLayout(layout)

    def _on_mix_clicked(self):
        """Handle mix button click."""
        class1 = self.class1_combo.currentText()
        class2 = self.class2_combo.currentText()
        randomize = self.random_checkbox.isChecked()
        self.mix_requested.emit(class1, class2, randomize)

    def update_class_list(self, class_names: List[str]):
        """Update the list of available classes."""
        self.class1_combo.clear()
        self.class2_combo.clear()
        self.class1_combo.addItems(class_names)
        self.class2_combo.addItems(class_names)
