"""Main entry point for ClassMixer application."""
import sys
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt
from ui.main_window import ClassMixerMainWindow


def main():
    """Main function to run the application."""
    app = QApplication(sys.argv)
    
    # Set Arabic layout direction
    app.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
    
    # Create and show main window
    window = ClassMixerMainWindow()
    window.setWindowTitle("برنامج خلط الشعب الدراسية")
    window.show()
    
    sys.exit(app.exec())


if __name__ == '__main__':
    main()
