from PyQt6.QtWidgets import QGraphicsItem, QGraphicsTextItem, QGraphicsPixmapItem, QGraphicsRectItem
from PyQt6.QtGui import QFont, QColor, QPen, QPixmap
from PyQt6.QtCore import Qt, QRectF

class DraggableItemMixin:
    def __init__(self, element_id, field_type):
        self.element_id = element_id
        self.field_type = field_type
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges)

class CanvasTextField(QGraphicsTextItem, DraggableItemMixin):
    def __init__(self, element_id, text, x, y):
        super().__init__(text)
        DraggableItemMixin.__init__(self, element_id, "text")
        self.setPos(x, y)
        self.setDefaultTextColor(QColor("#000000"))

    def itemChange(self, change, value):
        if change == QGraphicsItem.GraphicsItemChange.ItemPositionChange:
            # Notify canvas of position change if needed
            pass
        return super().itemChange(change, value)

class CanvasImageField(QGraphicsPixmapItem, DraggableItemMixin):
    def __init__(self, element_id, pixmap, x, y):
        super().__init__(pixmap)
        DraggableItemMixin.__init__(self, element_id, "image")
        self.setPos(x, y)

class CanvasQRCodeField(QGraphicsPixmapItem, DraggableItemMixin):
    def __init__(self, element_id, pixmap, x, y):
        super().__init__(pixmap)
        DraggableItemMixin.__init__(self, element_id, "qrcode")
        self.setPos(x, y)

class CanvasBarcodeField(QGraphicsPixmapItem, DraggableItemMixin):
    def __init__(self, element_id, pixmap, x, y):
        super().__init__(pixmap)
        DraggableItemMixin.__init__(self, element_id, "barcode")
        self.setPos(x, y)
