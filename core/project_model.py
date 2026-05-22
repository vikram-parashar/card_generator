import json
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional

@dataclass
class FieldElement:
    type: str
    excel_column: str
    x: int
    y: int

@dataclass
class TextField(FieldElement):
    font_family: str = "Arial"
    font_size: int = 12
    font_color: str = "#000000"
    is_bold: bool = False
    is_italic: bool = False
    is_underline: bool = False
    alignment: str = "left"
    max_width: Optional[int] = None
    max_height: Optional[int] = None

@dataclass
class ImageField(FieldElement):
    width: int = 100
    height: int = 100
    keep_aspect_ratio: bool = True

@dataclass
class QRCodeField(FieldElement):
    size: int = 100
    fill_color: str = "#000000"
    back_color: str = "#FFFFFF"

@dataclass
class BarcodeField(FieldElement):
    width: int = 150
    height: int = 50
    barcode_type: str = "code128"
    display_value: bool = True

@dataclass
class TilingSettings:
    sheet_width: int = 2480
    sheet_height: int = 3508
    card_width: int = 600
    card_height: int = 400
    gap_x: int = 20
    gap_y: int = 20
    margin_x: int = 50
    margin_y: int = 50
    cards_per_row: int = 0  # 0 means auto-calculate
    cards_per_col: int = 0  # 0 means auto-calculate

@dataclass
class ProjectModel:
    project_name: str = "New Project"
    project_file_path: Optional[str] = None
    template_image_path: Optional[str] = None
    excel_file_path: Optional[str] = None
    image_folder_path: Optional[str] = None
    selected_excel_rows: List[int] = field(default_factory=list)
    fields: List[FieldElement] = field(default_factory=list)
    tiling_settings: TilingSettings = field(default_factory=TilingSettings)

    def to_dict(self) -> Dict[str, Any]:
        data = self.__dict__.copy()
        data["fields"] = [f.__dict__ for f in self.fields]
        data["tiling_settings"] = self.tiling_settings.__dict__
        return data

    @classmethod
    def from_dict(cls, data: Dict[str, Any]):
        tiling_settings = TilingSettings(**data.pop("tiling_settings", {}))
        fields_data = data.pop("fields", [])
        fields = []
        for f_data in fields_data:
            field_type = f_data.pop("type")
            if field_type == "text":
                fields.append(TextField(**f_data))
            elif field_type == "image":
                fields.append(ImageField(**f_data))
            elif field_type == "qrcode":
                fields.append(QRCodeField(**f_data))
            elif field_type == "barcode":
                fields.append(BarcodeField(**f_data))
        return cls(fields=fields, tiling_settings=tiling_settings, **data)

    def save_to_json(self, file_path: str):
        with open(file_path, 'w') as f:
            json.dump(self.to_dict(), f, indent=4)

    @classmethod
    def load_from_json(cls, file_path: str):
        with open(file_path, 'r') as f:
            data = json.load(f)
        return cls.from_dict(data)
