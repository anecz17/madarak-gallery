"""Create pipeline composite images for the Pixel Calibration section.

For each distance: [Original] [Sobel] [Crop A] [Crop B]
Crop panels are auto-trimmed around the bird so it's always visible.
The 1000m original gets a zoomed inset from the original photo.
"""

from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
import os

BASE = "/d1/madarak/madarak-gallery/img/calib"
TARGET_H = 1200  # output panel height in pixels
GAP = 8  # gap between panels
LABEL_H = 50  # height of label bar at top

DISTANCES = [
    ("50m",   "50m_6F0A0484.JPG",   "sobel50m_6F0A0484.JPG",   "50A.jpg",   "50B.jpg"),
    ("150m",  "150m_6F0A0490.JPG",  "sobel150m_6F0A0490.JPG",  "150A.jpg",  "150B.jpg"),
    ("300m",  "300m_6F0A0496.JPG",  "sobel300m_6F0A0496.JPG",  "300A.jpg",  "300B.jpg"),
    ("600m",  "600m_6F0A0504.JPG",  "sobel600m_6F0A0504.JPG",  "600A.jpg",  "600B.jpg"),
    ("1000m", "1000m_6F0A0514.JPG", "sobel1000m_6F0A0514.JPG", "1000A.jpg", "1000B.jpg"),
]

STEP_LABELS = ["Original", "Sobel edge detection", "Crop A", "Crop B"]


def resize_to_height(img, h):
    """Resize image to target height, preserving aspect ratio."""
    ratio = h / img.height
    return img.resize((int(img.width * ratio), h), Image.LANCZOS)


def get_font(size):
    """Try to get a readable font."""
    for path in [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/dejavu-sans-fonts/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/google-noto/NotoSans-Bold.ttf",
    ]:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def find_bird_bbox(crop_img, threshold=25, padding_factor=2.0):
    """Find bounding box of bright pixels (the bird) in a sobel crop.
    Returns (left, top, right, bottom) with padding."""
    arr = np.array(crop_img.convert("L"))
    bright = np.where(arr > threshold)
    if len(bright[0]) == 0:
        # No bright pixels found, return center region
        h, w = arr.shape
        cx, cy = w // 2, h // 2
        s = min(w, h) // 4
        return (cx - s, cy - s, cx + s, cy + s)

    top, bottom = bright[0].min(), bright[0].max()
    left, right = bright[1].min(), bright[1].max()

    # Add padding proportional to bird size
    bird_h = bottom - top
    bird_w = right - left
    pad_h = int(bird_h * padding_factor)
    pad_w = int(bird_w * padding_factor)

    # Ensure minimum size
    min_size = 80
    if bird_h < min_size:
        pad_h = max(pad_h, min_size)
    if bird_w < min_size:
        pad_w = max(pad_w, min_size)

    h, w = arr.shape
    left = max(0, left - pad_w)
    top = max(0, top - pad_h)
    right = min(w, right + pad_w)
    bottom = min(h, bottom + pad_h)

    # Make it square-ish (slightly wider than tall for nice display)
    cx = (left + right) // 2
    cy = (top + bottom) // 2
    half = max(right - left, bottom - top) // 2
    left = max(0, cx - int(half * 1.2))
    right = min(w, cx + int(half * 1.2))
    top = max(0, cy - half)
    bottom = min(h, cy + half)

    return (left, top, right, bottom)


def tight_crop(img, threshold=25, padding_factor=2.0):
    """Extract just the region around the bird from a sobel crop image."""
    bbox = find_bird_bbox(img, threshold, padding_factor)
    return img.crop(bbox), bbox


def add_original_inset(panel, orig_full, sobel_full, threshold=25):
    """Add a zoomed inset on the original panel showing where the bird is.
    Uses the sobel image to find the bird location, then crops the original."""
    # Find bird in sobel
    bbox = find_bird_bbox(sobel_full, threshold, padding_factor=3.0)

    # Crop from original at those coordinates
    inset_source = orig_full.crop(bbox)

    # Resize inset to be about 1/3 of panel size
    inset_w = panel.width // 3
    ratio = inset_w / inset_source.width
    inset_h = int(inset_source.height * ratio)
    inset = inset_source.resize((inset_w, inset_h), Image.LANCZOS)

    draw = ImageDraw.Draw(panel)
    margin = 15
    x = panel.width - inset_w - margin
    y = panel.height - inset_h - margin

    # White border + red outline
    border = 4
    draw.rectangle(
        [x - border - 2, y - border - 2, x + inset_w + border + 2, y + inset_h + border + 2],
        outline="red", width=3
    )
    draw.rectangle(
        [x - 1, y - 1, x + inset_w + 1, y + inset_h + 1],
        outline="white", width=2
    )
    panel.paste(inset, (x, y))

    # Label
    font = get_font(26)
    draw.text((x + 8, y + 6), "Zoomed", fill="red", font=font,
              stroke_width=2, stroke_fill="white")

    # Draw rectangle on original panel showing where the inset came from
    # Scale bbox to panel coordinates
    scale = panel.height / orig_full.height
    bx1 = int(bbox[0] * scale)
    by1 = int(bbox[1] * scale)
    bx2 = int(bbox[2] * scale)
    by2 = int(bbox[3] * scale)
    draw.rectangle([bx1, by1, bx2, by2], outline="red", width=3)

    return panel


def create_composite(dist_label, orig_file, sobel_file, cropA_file, cropB_file):
    """Create a single pipeline composite strip."""
    panel_h = TARGET_H - LABEL_H

    # Load full-size images
    orig_full = Image.open(os.path.join(BASE, orig_file)).convert("RGB")
    sobel_full = Image.open(os.path.join(BASE, sobel_file)).convert("RGB")
    cropA_full = Image.open(os.path.join(BASE, cropA_file)).convert("RGB")
    cropB_full = Image.open(os.path.join(BASE, cropB_file)).convert("RGB")

    # Resize original and sobel to panel height
    orig_panel = resize_to_height(orig_full, panel_h)
    sobel_panel = resize_to_height(sobel_full, panel_h)

    # Tight-crop around the bird in crops, then resize to panel height
    cropA_tight, _ = tight_crop(cropA_full)
    cropB_tight, _ = tight_crop(cropB_full)
    cropA_panel = resize_to_height(cropA_tight, panel_h)
    cropB_panel = resize_to_height(cropB_tight, panel_h)

    # For 1000m, add zoomed inset on original panel
    if dist_label == "1000m":
        orig_panel = add_original_inset(orig_panel, orig_full, sobel_full)

    panels = [orig_panel, sobel_panel, cropA_panel, cropB_panel]

    # Calculate total width
    total_w = sum(p.width for p in panels) + GAP * (len(panels) - 1)

    # Create canvas
    canvas = Image.new("RGB", (total_w, TARGET_H), (255, 255, 255))
    draw = ImageDraw.Draw(canvas)

    # Draw labels and paste panels
    font_label = get_font(32)
    font_dist = get_font(40)

    x = 0
    for i, (panel, label) in enumerate(zip(panels, STEP_LABELS)):
        # Label centered above panel
        bbox = draw.textbbox((0, 0), label, font=font_label)
        tw = bbox[2] - bbox[0]
        lx = x + (panel.width - tw) // 2
        draw.text((lx, 8), label, fill=(50, 50, 50), font=font_label)

        # Paste panel
        canvas.paste(panel, (x, LABEL_H))
        x += panel.width + GAP

    # Distance badge
    badge_text = dist_label
    bbox = draw.textbbox((0, 0), badge_text, font=font_dist)
    bw, bh = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.rectangle([0, 0, bw + 24, bh + 16], fill=(30, 30, 30))
    draw.text((12, 4), badge_text, fill="white", font=font_dist)

    # Save
    out_path = os.path.join(BASE, f"pipeline_{dist_label}.jpg")
    canvas.save(out_path, "JPEG", quality=85)
    print(f"Saved {out_path} ({canvas.width}x{canvas.height})")
    return canvas.size


if __name__ == "__main__":
    for dist in DISTANCES:
        create_composite(*dist)
    print("Done!")
