# ui/theme_manager.py
from PyQt5.QtGui import QPalette, QColor
from PyQt5.QtCore import Qt

class ThemeManager:
    @staticmethod
    def dark_theme():
        palette = QPalette()
        palette.setColor(QPalette.Window, QColor(53, 53, 53))
        palette.setColor(QPalette.WindowText, Qt.white)
        palette.setColor(QPalette.Base, QColor(25, 25, 25))
        palette.setColor(QPalette.AlternateBase, QColor(53, 53, 53))
        palette.setColor(QPalette.ToolTipBase, Qt.white)
        palette.setColor(QPalette.ToolTipText, Qt.white)
        palette.setColor(QPalette.Text, Qt.white)
        palette.setColor(QPalette.Button, QColor(53, 53, 53))
        palette.setColor(QPalette.ButtonText, Qt.white)
        palette.setColor(QPalette.BrightText, Qt.red)
        palette.setColor(QPalette.Link, QColor(42, 130, 218))
        palette.setColor(QPalette.Highlight, QColor(42, 130, 218))
        palette.setColor(QPalette.HighlightedText, Qt.black)
        return palette

    @staticmethod
    def light_theme():
        return QPalette()

    @staticmethod
    def get_dark_stylesheet():
        return """
        QMainWindow {
            background-color: #2b2b2b;
            color: #ffffff;
        }
        QWidget {
            background-color: #2b2b2b;
            color: #ffffff;
        }
        QTreeWidget {
            background-color: #3c3c3c;
            color: #ffffff;
            border: 1px solid #555555;
        }
        QTreeWidget::item {
            padding: 5px;
            border-bottom: 1px solid #444444;
        }
        QTreeWidget::item:selected {
            background-color: #2a82da;
        }
        QTextEdit {
            background-color: #1e1e1e;
            color: #d4d4d4;
            border: 1px solid #555555;
        }
        QTabWidget::pane {
            border: 1px solid #555555;
            background-color: #2b2b2b;
        }
        QTabBar::tab {
            background-color: #3c3c3c;
            color: #ffffff;
            padding: 8px 16px;
            border: 1px solid #555555;
            border-bottom: none;
            border-top-left-radius: 4px;
            border-top-right-radius: 4px;
        }
        QTabBar::tab:selected {
            background-color: #2b2b2b;
            border-bottom: 1px solid #2b2b2b;
        }
        QGroupBox {
            color: #ffffff;
            border: 2px solid #555555;
            border-radius: 5px;
            margin-top: 1ex;
            font-weight: bold;
        }
        QGroupBox::title {
            subcontrol-origin: margin;
            subcontrol-position: top center;
            padding: 0 5px;
            background-color: #2b2b2b;
        }
        QScrollArea {
            background-color: #2b2b2b;
            border: none;
        }
        QFrame {
            background-color: #3c3c3c;
        }
        QToolBar {
            background-color: #353535;
            border: none;
            spacing: 3px;
        }
        QToolButton {
            background-color: #454545;
            color: #ffffff;
            border: 1px solid #555555;
            border-radius: 3px;
            padding: 5px;
        }
        QToolButton:hover {
            background-color: #505050;
        }
        QToolButton:pressed {
            background-color: #2a82da;
        }
        QStatusBar {
            background-color: #353535;
            color: #cccccc;
        }
        """

    @staticmethod
    def get_light_stylesheet():
        return """
        QMainWindow {
            background-color: #f0f0f0;
        }
        QTreeWidget {
            border: 1px solid #cccccc;
        }
        QTreeWidget::item {
            padding: 5px;
            border-bottom: 1px solid #eeeeee;
        }
        QTreeWidget::item:selected {
            background-color: #2a82da;
            color: white;
        }
        QTabBar::tab {
            background-color: #e0e0e0;
            padding: 8px 16px;
            border: 1px solid #cccccc;
            border-bottom: none;
            border-top-left-radius: 4px;
            border-top-right-radius: 4px;
        }
        QTabBar::tab:selected {
            background-color: #ffffff;
            border-bottom: 1px solid #ffffff;
        }
        QGroupBox {
            border: 2px solid #cccccc;
            border-radius: 5px;
            margin-top: 1ex;
            font-weight: bold;
        }
        QGroupBox::title {
            subcontrol-origin: margin;
            subcontrol-position: top center;
            padding: 0 5px;
            background-color: #f0f0f0;
        }
        QToolBar {
            background-color: #e8e8e8;
            border-bottom: 1px solid #cccccc;
        }
        QToolButton {
            background-color: #ffffff;
            border: 1px solid #cccccc;
            border-radius: 3px;
            padding: 5px;
        }
        QToolButton:hover {
            background-color: #f0f0f0;
        }
        QToolButton:pressed {
            background-color: #2a82da;
            color: white;
        }
        """