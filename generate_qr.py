#!/usr/bin/env python3
"""Regenerate the QR code with your actual gallery URL.

Usage:
    python3 generate_qr.py https://your-username.github.io/madarak-gallery/
"""
import sys
import qrcode
from qrcode.image.styledpil import StyledPilImage
from qrcode.image.styles.moduledrawers import RoundedModuleDrawer
from PIL import Image, ImageDraw

def main():
    if len(sys.argv) < 2:
        print("Usage: python3 generate_qr.py <URL>")
        sys.exit(1)

    url = sys.argv[1]
    print(f"Generating QR code for: {url}")

    qr = qrcode.QRCode(
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=20,
        border=3,
    )
    qr.add_data(url)
    qr.make(fit=True)

    img = qr.make_image(
        image_factory=StyledPilImage,
        module_drawer=RoundedModuleDrawer(),
        fill_color="#1a2535",
        back_color="white",
    ).convert("RGBA")
    img.save("qr-code.png", dpi=(300, 300))

    # Bordered version for poster
    bordered = Image.new("RGBA", (img.width + 40, img.height + 40), (255, 255, 255, 255))
    draw = ImageDraw.Draw(bordered)
    draw.rounded_rectangle(
        [8, 8, bordered.width - 9, bordered.height - 9],
        radius=16, outline=(72, 187, 120, 200), width=3,
    )
    bordered.paste(img, (20, 20))
    bordered.save("qr-code-bordered.png", dpi=(300, 300))

    print(f"Saved: qr-code.png ({img.width}x{img.height})")
    print(f"Saved: qr-code-bordered.png ({bordered.width}x{bordered.height})")

if __name__ == "__main__":
    main()
