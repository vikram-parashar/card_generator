import os
from PIL import Image, ImageDraw, ImageFont
from core.project_model import ProjectModel, TextField, ImageField, QRCodeField, BarcodeField
from utils.image_utils import generate_qr_code, generate_barcode

class GeneratorEngine:
    def __init__(self, project_model: ProjectModel):
        self.project_model = project_model

    def generate_cards(self, output_dir, progress_callback=None):
        if not self.project_model.excel_file_path or not self.project_model.template_image_path:
            return False

        import pandas as pd
        df = pd.read_excel(self.project_model.excel_file_path)
        
        # Filter rows if specified
        if self.project_model.selected_excel_rows:
            df = df.iloc[self.project_model.selected_excel_rows]

        total_rows = len(df)
        os.makedirs(output_dir, exist_ok=True)

        for i, (idx, row) in enumerate(df.iterrows()):
            card = self._generate_single_card(row)
            if card:
                card.save(os.path.join(output_dir, f"card_{idx}.png"))
            
            if progress_callback:
                progress_callback(int((i + 1) / total_rows * 100))
        
        return True

    def _generate_single_card(self, row_data):
        template = Image.open(self.project_model.template_image_path).convert("RGBA")
        draw = ImageDraw.Draw(template)

        for field in self.project_model.fields:
            value = str(row_data.get(field.excel_column, ""))
            
            if isinstance(field, TextField):
                # Simple text drawing, could be improved with better font handling
                try:
                    font = ImageFont.truetype(field.font_family, field.font_size)
                except:
                    font = ImageFont.load_default()
                draw.text((field.x, field.y), value, fill=field.font_color, font=font)
            
            elif isinstance(field, QRCodeField):
                qr_img = generate_qr_code(value, fill_color=field.fill_color, back_color=field.back_color)
                qr_img = qr_img.resize((field.size, field.size))
                template.paste(qr_img, (field.x, field.y), qr_img)
            
            elif isinstance(field, BarcodeField):
                bc_img = generate_barcode(value, barcode_type=field.barcode_type)
                if bc_img:
                    bc_img = bc_img.resize((field.width, field.height))
                    template.paste(bc_img, (field.x, field.y), bc_img)
            
            elif isinstance(field, ImageField):
                if self.project_model.image_folder_path:
                    img_path = os.path.join(self.project_model.image_folder_path, value)
                    if os.path.exists(img_path):
                        img = Image.open(img_path).convert("RGBA")
                        img = img.resize((field.width, field.height))
                        template.paste(img, (field.x, field.y), img)

        return template
