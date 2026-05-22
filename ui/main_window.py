import os
import sys
from PyQt6.QtWidgets import (
    QMainWindow, QTabWidget, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLineEdit, QLabel, QFileDialog, QTableWidget, QTableWidgetItem,
    QHeaderView, QAbstractItemView, QMenuBar, QMenu, QGroupBox, QFormLayout, QSpinBox
)
from PyQt6.QtCore import QMimeData
from PyQt6.QtGui import QDrag
from PyQt6.QtGui import QColor
from PyQt6.QtCore import Qt

from core.data_manager import DataManager
from core.project_model import ProjectModel
from config import WINDOW_TITLE, WINDOW_WIDTH, WINDOW_HEIGHT
from ui.log_viewer import LogViewer
from ui.template_canvas import TemplateCanvas
from ui.properties_panel import PropertiesPanel
from core.field_elements import CanvasTextField, CanvasImageField

class DraggableTableWidget(QTableWidget):
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            item = self.itemAt(event.pos())
            if item:
                drag = QDrag(self)
                mime_data = QMimeData()
                mime_data.setText(item.text())
                drag.setMimeData(mime_data)
                drag.exec(Qt.DropAction.CopyAction)
        super().mousePressEvent(event)

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(WINDOW_TITLE)
        self.setGeometry(100, 100, WINDOW_WIDTH, WINDOW_HEIGHT)

        self.data_manager = DataManager()
        self.project_model = ProjectModel()

        self._setup_menu_bar()

        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.layout = QVBoxLayout(self.central_widget)

        self.tab_widget = QTabWidget()
        self.layout.addWidget(self.tab_widget)

        # Create tabs
        self.data_tab = QWidget()
        self.design_tab = QWidget()
        self.generate_tab = QWidget()
        self.settings_tab = QWidget()

        self.tab_widget.addTab(self.data_tab, "Data")
        self.tab_widget.addTab(self.design_tab, "Design")
        self.tab_widget.addTab(self.generate_tab, "Generate")
        self.tab_widget.addTab(self.settings_tab, "Settings")

        self._setup_data_tab()
        self._setup_design_tab()
        self._setup_generate_tab()
        self._setup_settings_tab()

        self.log_viewer = LogViewer()
        self.layout.addWidget(self.log_viewer)

    def _setup_menu_bar(self):
        menu_bar = self.menuBar()

        file_menu = menu_bar.addMenu("&File")

        new_action = file_menu.addAction("&New Project")
        new_action.triggered.connect(self._new_project)

        open_action = file_menu.addAction("&Open Project...")
        open_action.triggered.connect(self.load_project)

        save_action = file_menu.addAction("&Save Project")
        save_action.triggered.connect(self.save_project)

        save_as_action = file_menu.addAction("Save Project &As...")
        save_as_action.triggered.connect(self.save_project_as)

        file_menu.addSeparator()

        exit_action = file_menu.addAction("E&xit")
        exit_action.triggered.connect(self.close)

    def _setup_data_tab(self):
        layout = QVBoxLayout(self.data_tab)

        # Excel File Selection
        excel_layout = QHBoxLayout()
        self.excel_path_input = QLineEdit()
        self.excel_path_input.setPlaceholderText("Select Excel file...")
        self.excel_path_input.setReadOnly(True)
        self.excel_path_input.textChanged.connect(self._excel_path_changed)
        excel_layout.addWidget(self.excel_path_input)

        self.browse_excel_button = QPushButton("Browse")
        self.browse_excel_button.clicked.connect(self._browse_excel_file)
        excel_layout.addWidget(self.browse_excel_button)
        layout.addLayout(excel_layout)

        # Excel Data Display
        self.excel_table = QTableWidget()
        self.excel_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.excel_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.excel_table.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.excel_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.excel_table)

    def _setup_design_tab(self):
        layout = QHBoxLayout(self.design_tab)

        # Left side: Column list for dragging
        self.column_list = DraggableTableWidget()
        self.column_list.setColumnCount(1)
        self.column_list.setHorizontalHeaderLabels(["Excel Columns"])
        self.column_list.setDragEnabled(True)
        self.column_list.setFixedWidth(200)
        
        left_layout = QVBoxLayout()
        left_layout.addWidget(self.column_list)
        
        self.load_template_button = QPushButton("Load Template Image")
        self.load_template_button.clicked.connect(self._browse_template_image)
        left_layout.addWidget(self.load_template_button)
        
        layout.addLayout(left_layout)

        # Middle: Template Canvas
        self.canvas = TemplateCanvas()
        self.canvas.field_dropped.connect(self._add_field_to_canvas)
        self.canvas.field_selected.connect(self._on_field_selected)
        layout.addWidget(self.canvas)

        # Right side: Properties Panel
        self.properties_panel = PropertiesPanel()
        self.properties_panel.setFixedWidth(250)
        self.properties_panel.property_changed.connect(self._update_field_properties)
        layout.addWidget(self.properties_panel)

    def _add_field_to_canvas(self, column_name, x, y):
        # Create a text field by default
        from core.project_model import TextField
        field = TextField(type="text", excel_column=column_name, x=int(x), y=int(y))
        self.project_model.fields.append(field)
        
        text_item = CanvasTextField(column_name, column_name, x, y)
        self.canvas.scene.addItem(text_item)
        self.log_viewer.append_log(f"Added field: {column_name} at ({x}, {y})")

    def _on_field_selected(self, item):
        self.properties_panel.set_item(item)

    def _update_field_properties(self, properties):
        item = self.properties_panel.current_item
        if not item:
            return

        # Find the corresponding field in project_model
        # This is a simplified search based on excel_column name
        field = next((f for f in self.project_model.fields if f.excel_column == item.element_id), None)
        if not field:
            return

        if "x" in properties:
            field.x = properties["x"]
        if "y" in properties:
            field.y = properties["y"]
        
        item.setPos(field.x, field.y)

        if isinstance(field, TextField) and isinstance(item, CanvasTextField):
            if "font_family" in properties:
                field.font_family = properties["font_family"]
            if "font_size" in properties:
                field.font_size = properties["font_size"]
            if "is_bold" in properties:
                field.is_bold = properties["is_bold"]
            if "font_color" in properties:
                field.font_color = properties["font_color"]
            
            font = item.font()
            font.setFamily(field.font_family)
            font.setPointSize(field.font_size)
            font.setBold(field.is_bold)
            item.setFont(font)
            item.setDefaultTextColor(QColor(field.font_color))
        
        # Handle type conversion (text to qr/barcode)
        if "type" in properties:
            new_type = properties["type"]
            if new_type != field.type:
                from core.project_model import QRCodeField, BarcodeField, TextField
                if new_type == "qrcode":
                    new_field = QRCodeField(type="qrcode", excel_column=field.excel_column, x=field.x, y=field.y)
                elif new_type == "barcode":
                    new_field = BarcodeField(type="barcode", excel_column=field.excel_column, x=field.x, y=field.y)
                else:
                    new_field = TextField(type="text", excel_column=field.excel_column, x=field.x, y=field.y)
                
                # Replace in project model
                idx = self.project_model.fields.index(field)
                self.project_model.fields[idx] = new_field
                self.log_viewer.append_log(f"Converted {field.excel_column} to {new_type}")


    def _setup_generate_tab(self):
        layout = QVBoxLayout(self.generate_tab)

        # Output Directory Selection
        output_layout = QHBoxLayout()
        self.output_path_input = QLineEdit()
        self.output_path_input.setPlaceholderText("Select output directory...")
        output_layout.addWidget(self.output_path_input)

        self.browse_output_button = QPushButton("Browse")
        self.browse_output_button.clicked.connect(self._browse_output_dir)
        output_layout.addWidget(self.browse_output_button)
        layout.addLayout(output_layout)

        # Progress Bar
        from PyQt6.QtWidgets import QProgressBar
        self.progress_bar = QProgressBar()
        layout.addWidget(self.progress_bar)

        # Generate Button
        self.generate_button = QPushButton("Generate All Cards")
        self.generate_button.clicked.connect(self._generate_cards)
        layout.addWidget(self.generate_button)

        # Tiling Section
        tiling_group = QGroupBox("Tiling and Export")
        tiling_layout = QVBoxLayout()
        self.tile_button = QPushButton("Tile Generated Cards into Sheet")
        self.tile_button.clicked.connect(self._tile_cards)
        tiling_layout.addWidget(self.tile_button)
        tiling_group.setLayout(tiling_layout)
        layout.addWidget(tiling_group)

    def _setup_settings_tab(self):
        layout = QVBoxLayout(self.settings_tab)
        form_layout = QFormLayout()

        self.sheet_width_spin = QSpinBox()
        self.sheet_width_spin.setRange(100, 10000)
        self.sheet_width_spin.setValue(2480)
        form_layout.addRow("Sheet Width (px):", self.sheet_width_spin)

        self.sheet_height_spin = QSpinBox()
        self.sheet_height_spin.setRange(100, 10000)
        self.sheet_height_spin.setValue(3508)
        form_layout.addRow("Sheet Height (px):", self.sheet_height_spin)

        self.card_width_spin = QSpinBox()
        self.card_width_spin.setRange(10, 5000)
        self.card_width_spin.setValue(600)
        form_layout.addRow("Card Width (px):", self.card_width_spin)

        self.card_height_spin = QSpinBox()
        self.card_height_spin.setRange(10, 5000)
        self.card_height_spin.setValue(400)
        form_layout.addRow("Card Height (px):", self.card_height_spin)

        self.gap_x_spin = QSpinBox()
        self.gap_x_spin.setRange(0, 500)
        self.gap_x_spin.setValue(20)
        form_layout.addRow("Horizontal Gap (px):", self.gap_x_spin)

        self.gap_y_spin = QSpinBox()
        self.gap_y_spin.setRange(0, 500)
        self.gap_y_spin.setValue(20)
        form_layout.addRow("Vertical Gap (px):", self.gap_y_spin)

        self.cards_per_row_spin = QSpinBox()
        self.cards_per_row_spin.setRange(0, 50)
        self.cards_per_row_spin.setValue(0)
        self.cards_per_row_spin.setSpecialValueText("Auto")
        form_layout.addRow("Cards Per Row:", self.cards_per_row_spin)

        self.cards_per_col_spin = QSpinBox()
        self.cards_per_col_spin.setRange(0, 50)
        self.cards_per_col_spin.setValue(0)
        self.cards_per_col_spin.setSpecialValueText("Auto")
        form_layout.addRow("Cards Per Column:", self.cards_per_col_spin)

        layout.addLayout(form_layout)

    def _browse_output_dir(self):
        dir_path = QFileDialog.getExistingDirectory(self, "Select Output Directory")
        if dir_path:
            self.output_path_input.setText(dir_path)

    def _generate_cards(self):
        from core.generator_engine import GeneratorEngine
        output_dir = self.output_path_input.text()
        if not output_dir:
            self.log_viewer.append_log("Error: No output directory selected.")
            return

        engine = GeneratorEngine(self.project_model)
        self.log_viewer.append_log("Starting batch generation...")
        if engine.generate_cards(output_dir, self.progress_bar.setValue):
            self.log_viewer.append_log("Generation completed successfully.")
        else:
            self.log_viewer.append_log("Generation failed. Check template and Excel paths.")

    def _tile_cards(self):
        from core.tiling_engine import TilingEngine
        from core.project_model import TilingSettings
        import glob

        output_dir = self.output_path_input.text()
        if not output_dir:
            return

        settings = TilingSettings(
            sheet_width=self.sheet_width_spin.value(),
            sheet_height=self.sheet_height_spin.value(),
            card_width=self.card_width_spin.value(),
            card_height=self.card_height_spin.value(),
            gap_x=self.gap_x_spin.value(),
            gap_y=self.gap_y_spin.value(),
            cards_per_row=self.cards_per_row_spin.value(),
            cards_per_col=self.cards_per_col_spin.value()
        )
        
        engine = TilingEngine(settings)
        image_paths = glob.glob(os.path.join(output_dir, "card_*.png"))
        
        output_file, _ = QFileDialog.getSaveFileName(self, "Save Tiled Sheet", "", "PNG Files (*.png);;PDF Files (*.pdf);;JPG Files (*.jpg)")
        if output_file:
            if engine.tile_images(image_paths, output_file):
                self.log_viewer.append_log(f"Tiled sheet saved to {output_file}")
            else:
                self.log_viewer.append_log("Tiling failed.")

    def _browse_excel_file(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Select Excel File", "", "Excel Files (*.xlsx *.xls)")
        if file_path:
            self.excel_path_input.setText(file_path)

    def _browse_template_image(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Select Template Image", "", "Image Files (*.png *.jpg *.jpeg *.bmp)")
        if file_path:
            self.canvas.set_template_image(file_path)
            self.project_model.template_image_path = file_path
            self.log_viewer.append_log(f"Template image loaded: {file_path}")

    def _excel_path_changed(self, path):
        if self.data_manager.load_excel(path):
            self._display_excel_data()
            self.project_model.excel_file_path = path
        else:
            self.excel_table.setRowCount(0)
            self.excel_table.setColumnCount(0)
            self.excel_table.clear()
            self.project_model.excel_file_path = None

    def _display_excel_data(self):
        df = self.data_manager.get_excel_data()
        if df is not None:
            # Update data table
            self.excel_table.setRowCount(df.shape[0])
            self.excel_table.setColumnCount(df.shape[1])
            self.excel_table.setHorizontalHeaderLabels(df.columns.tolist())

            for row_idx, row_data in df.iterrows():
                for col_idx, value in enumerate(row_data):
                    item = QTableWidgetItem(str(value))
                    self.excel_table.setItem(row_idx, col_idx, item)

            # Update column list for dragging
            columns = df.columns.tolist()
            self.column_list.setRowCount(len(columns))
            for i, col in enumerate(columns):
                item = QTableWidgetItem(col)
                item.setFlags(item.flags() | Qt.ItemFlag.ItemIsDragEnabled)
                self.column_list.setItem(i, 0, item)
            self.excel_table.setRowCount(df.shape[0])
            self.excel_table.setColumnCount(df.shape[1])
            self.excel_table.setHorizontalHeaderLabels(df.columns.tolist())

            for row_idx, row_data in df.iterrows():
                for col_idx, value in enumerate(row_data):
                    item = QTableWidgetItem(str(value))
                    self.excel_table.setItem(row_idx, col_idx, item)
        else:
            self.excel_table.setRowCount(0)
            self.excel_table.setColumnCount(0)
            self.excel_table.clear()

    def _new_project(self):
        self.project_model = ProjectModel()
        self.data_manager.clear_excel_data()
        self._update_ui_from_project_model()

    def save_project(self):
        if self.project_model.project_name == "New Project" or not self.project_model.project_file_path:
            self.save_project_as()
        else:
            self.project_model.save_to_json(self.project_model.project_file_path)
            print(f"Project saved to {self.project_model.project_file_path}")

    def save_project_as(self):
        file_path, _ = QFileDialog.getSaveFileName(self, "Save Project As", "", "JSON Files (*.json)")
        if file_path:
            self.project_model.project_file_path = file_path
            self.project_model.save_to_json(file_path)
            print(f"Project saved to {file_path}")

    def load_project(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Load Project", "", "JSON Files (*.json)")
        if file_path:
            self.project_model = ProjectModel.load_from_json(file_path)
            self.project_model.project_file_path = file_path # Store the path for subsequent saves
            self._update_ui_from_project_model()
            print(f"Project loaded from {file_path}")

    def _update_ui_from_project_model(self):
        # Update Excel path and display data
        if self.project_model.excel_file_path:
            self.excel_path_input.setText(self.project_model.excel_file_path)
            # Data will be loaded and displayed by _excel_path_changed signal
        else:
            self.excel_path_input.clear()
            self.data_manager.clear_excel_data()
            self._display_excel_data()

        # TODO: Update other UI elements (design canvas, settings, etc.) based on project_model
