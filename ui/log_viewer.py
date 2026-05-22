from PyQt6.QtWidgets import QWidget, QVBoxLayout, QPushButton, QTextEdit, QScrollArea
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFontMetrics

class LogViewer(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()

    def init_ui(self):
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)
        self.layout.setSpacing(0)

        self.toggle_button = QPushButton("Show Logs")
        self.toggle_button.setCheckable(True)
        self.toggle_button.setChecked(False)
        self.toggle_button.clicked.connect(self.toggle_logs)
        self.layout.addWidget(self.toggle_button)

        self.log_area = QTextEdit()
        self.log_area.setReadOnly(True)
        self.log_area.hide()
        self.log_area.setStyleSheet("background-color: #2b2b2b; color: #ffffff; border: 1px solid #444444; font-family: Consolas, 'Courier New', monospace;")
        self.layout.addWidget(self.log_area)

        self.toggle_button.setStyleSheet("QPushButton { text-align: left; padding: 5px; }\nQPushButton::checked { background-color: #e0e0e0; }")

        # Timer to update button text with log count
        self.log_count = 0
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._update_button_text)
        self.timer.start(1000) # Update every second

    def toggle_logs(self):
        if self.toggle_button.isChecked():
            self.log_area.show()
            self.toggle_button.setText(f"Hide Logs ({self.log_count})")
        else:
            self.log_area.hide()
            self.toggle_button.setText(f"Show Logs ({self.log_count})")

    def append_log(self, message):
        self.log_area.append(message)
        self.log_count += 1
        self._update_button_text()

    def _update_button_text(self):
        if self.toggle_button.isChecked():
            self.toggle_button.setText(f"Hide Logs ({self.log_count})")
        else:
            self.toggle_button.setText(f"Show Logs ({self.log_count})")

    def clear_logs(self):
        self.log_area.clear()
        self.log_count = 0
        self._update_button_text()
