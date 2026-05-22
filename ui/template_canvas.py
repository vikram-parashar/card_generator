from PyQt6.QtWidgets import QGraphicsView, QGraphicsScene, QGraphicsPixmapItem
from PyQt6.QtGui import QPixmap, QDragEnterEvent, QDropEvent
from PyQt6.QtCore import Qt, pyqtSignal

class TemplateCanvas(QGraphicsView):
    field_dropped = pyqtSignal(str, float, float) # column_name, x, y
    field_selected = pyqtSignal(object)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.scene = QGraphicsScene(self)
        self.setScene(self.scene)
        self.setAcceptDrops(True)
        self.template_item = None

    def set_template_image(self, image_path):
        self.scene.clear()
        pixmap = QPixmap(image_path)
        self.template_item = QGraphicsPixmapItem(pixmap)
        self.template_item.setZValue(-1) # Ensure template is always at the back
        self.scene.addItem(self.template_item)
        self.scene.setSceneRect(self.template_item.boundingRect())

    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasText():
            event.acceptProposedAction()

    def dropEvent(self, event: QDropEvent):
        if event.mimeData().hasText():
            column_name = event.mimeData().text()
            # Convert widget position to scene position
            pos = self.mapToScene(event.position().toPoint())
            self.field_dropped.emit(column_name, pos.x(), pos.y())
            event.acceptProposedAction()
        else:
            event.ignore()

    def mousePressEvent(self, event):
        item = self.itemAt(event.pos())
        if item and item != self.template_item:
            self.field_selected.emit(item)
        super().mousePressEvent(event)
