import os
from PIL import Image
from core.project_model import TilingSettings

class TilingEngine:
    def __init__(self, settings: TilingSettings):
        self.settings = settings

    def tile_images(self, image_paths, output_path):
        if not image_paths:
            return False

        # Calculate layout
        card_w = self.settings.card_width
        card_h = self.settings.card_height
        gap_x = self.settings.gap_x
        gap_y = self.settings.gap_y
        
        usable_w = self.settings.sheet_width - 2 * self.settings.margin_x
        usable_h = self.settings.sheet_height - 2 * self.settings.margin_y
        
        cols = self.settings.cards_per_row if self.settings.cards_per_row > 0 else max(1, (usable_w + gap_x) // (card_w + gap_x))
        rows = self.settings.cards_per_col if self.settings.cards_per_col > 0 else max(1, (usable_h + gap_y) // (card_h + gap_y))
        
        cards_per_sheet = cols * rows
        
        # Split images into sheets
        sheets_data = [image_paths[i:i + cards_per_sheet] for i in range(0, len(image_paths), cards_per_sheet)]
        
        for sheet_idx, sheet_images in enumerate(sheets_data):
            sheet = Image.new("RGBA", (self.settings.sheet_width, self.settings.sheet_height), (255, 255, 255, 255))
            
            # Calculate total grid size for centering
            current_cols = min(cols, len(sheet_images))
            current_rows = (len(sheet_images) + cols - 1) // cols
            
            grid_w = current_cols * card_w + (current_cols - 1) * gap_x
            grid_h = current_rows * card_h + (current_rows - 1) * gap_y
            
            start_x = (self.settings.sheet_width - grid_w) // 2
            start_y = (self.settings.sheet_height - grid_h) // 2
            
            for i, img_path in enumerate(sheet_images):
                row = i // cols
                col = i % cols
                
                img = Image.open(img_path).convert("RGBA")
                img = img.resize((card_w, card_h))
                
                x = start_x + col * (card_w + gap_x)
                y = start_y + row * (card_h + gap_y)
                
                sheet.paste(img, (x, y), img)
            
            # Save sheet
            if len(sheets_data) > 1:
                base, ext = os.path.splitext(output_path)
                sheet.save(f"{base}_sheet_{sheet_idx + 1}{ext}")
            else:
                sheet.save(output_path)
                
        return True
