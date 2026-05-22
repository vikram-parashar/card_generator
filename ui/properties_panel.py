from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QFormLayout, QLineEdit, QSpinBox, 
    QCheckBox, QComboBox, QLabel, QPushButton, QColorDialog, QGroupBox
)
from PyQt6.QtCore import pyqtSignal

class PropertiesPanel(QWidget):
    property_changed = pyqtSignal(dict)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()
        self.current_item = None

    def init_ui(self):
        self.layout = QVBoxLayout(self)
        self.form_layout = QFormLayout()
        self.layout.addLayout(self.form_layout)

        # Common properties
        self.x_spin = QSpinBox()
        self.x_spin.setRange(0, 10000)
        self.x_spin.valueChanged.connect(self._on_property_changed)
        self.form_layout.addRow("X:", self.x_spin)

        self.y_spin = QSpinBox()
        self.y_spin.setRange(0, 10000)
        self.y_spin.valueChanged.connect(self._on_property_changed)
        self.form_layout.addRow("Y:", self.y_spin)

        # Text specific properties
        self.font_combo = QComboBox()
        # Add some common fonts
        self.font_combo.addItems(["Arial", "Times New Roman", "Courier New", "Verdana"])
        self.font_combo.currentTextChanged.connect(self._on_property_changed)
        self.form_layout.addRow("Font:", self.font_combo)

        self.size_spin = QSpinBox()
        self.size_spin.setRange(1, 500)
        self.size_spin.valueChanged.connect(self._on_property_changed)
        self.form_layout.addRow("Size:", self.size_spin)

        self.bold_check = QCheckBox("Bold")
        self.bold_check.stateChanged.connect(self._on_property_changed)
        self.form_layout.addRow(self.bold_check)

        self.color_button = QPushButton("Select Color")
        self.color_button.clicked.connect(self._select_color)
        self.form_layout.addRow("Color:", self.color_button)

        # Type conversion
        self.type_group = QGroupBox("Convert To")
        type_layout = QVBoxLayout()
        self.type_combo = QComboBox()
        self.type_combo.addItems(["Text", "QR Code", "Barcode", "Image"])
        self.type_combo.currentTextChanged.connect(self._on_type_changed)
        type_layout.addWidget(self.type_combo)
        self.type_group.setLayout(type_layout)
        self.layout.addWidget(self.type_group)

    def _on_type_changed(self, new_type):
        if self.current_item:
            self.property_changed.emit({"type": new_type.lower()})

    def set_item(self, item):
        self.current_item = item
        # Update UI based on item properties
        # This is a simplified version
        self.x_spin.setValue(int(item.pos().x()))
        self.y_spin.setValue(int(item.pos().y()))
        
        if hasattr(item, 'font'):
            self.size_spin.setValue(item.font().pointSize())
            self.bold_check.setChecked(item.font().bold())

    def _on_property_changed(self):
        if not self.current_item:
            return
        
        properties = {
            "x": self.x_spin.value(),
            "y": self.y_spin.value(),
            "font_family": self.font_combo.currentText(),
            "font_size": self.size_spin.value(),
            "is_bold": self.bold_check.isChecked()
        }
        self.property_changed.emit(properties)

    def _select_color(self):
        color = QColorDialog.getColor()
        if color.isValid():
            self.property_changed.emit({"font_color": color.name()})
