import qrcode
import barcode
from barcode.writer import ImageWriter
from PIL import Image
from io import BytesIO

def generate_qr_code(data, fill_color="black", back_color="white"):
    qr = qrcode.QRCode(version=1, box_size=10, border=4)
    qr.add_data(data)
    qr.make(fit=True)
    img = qr.make_image(fill_color=fill_color, back_color=back_color)
    return img.convert("RGBA")

def generate_barcode(data, barcode_type="code128"):
    try:
        BARCODE_CLASS = barcode.get_barcode_class(barcode_type)
        writer = ImageWriter()
        buf = BytesIO()
        BARCODE_CLASS(data, writer=writer).write(buf)
        img = Image.open(buf)
        return img.convert("RGBA")
    except Exception as e:
        print(f"Error generating barcode: {e}")
        return None
