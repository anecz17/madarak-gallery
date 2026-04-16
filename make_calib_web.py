"""Create web-sized calibration images for the swipeable grid.
Originals + Sobels are resized to 1200px wide.
Crops A/B are tight-cropped around the bird, then resized.
All saved to img/calib/web/
"""

from PIL import Image, ImageDraw, ImageFont
import numpy as np
import os

BASE = "/d1/madarak/madarak-gallery/img/calib"
OUT = os.path.join(BASE, "web")
os.makedirs(OUT, exist_ok=True)

WEB_W = 1200  # target width for web images

DISTANCES = [
    ("50m",   "50m_6F0A0484.JPG",   "sobel50m_6F0A0484.JPG",   "50A.jpg",   "50B.jpg"),
    ("150m",  "150m_6F0A0490.JPG",  "sobel150m_6F0A0490.JPG",  "150A.jpg",  "150B.jpg"),
    ("300m",  "300m_6F0A0496.JPG",  "sobel300m_6F0A0496.JPG",  "300A.jpg",  "300B.jpg"),
    ("600m",  "600m_6F0A0504.JPG",  "sobel600m_6F0A0504.JPG",  "600A.jpg",  "600B.jpg"),
    ("1000m", "1000m_6F0A0514.JPG", "sobel1000m_6F0A0514.JPG", "1000A.jpg", "1000B.jpg"),
]


def resize_to_width(img, w):
    ratio = w / img.width
    return img.resize((w, int(img.height * ratio)), Image.LANCZOS)


def find_bird_bbox(crop_img, threshold=25, padding_factor=2.5):
    arr = np.array(crop_img.convert("L"))
    bright = np.where(arr > threshold)
    if len(bright[0]) == 0:
        h, w = arr.shape
        cx, cy = w // 2, h // 2
        s = min(w, h) // 4
        return (cx - s, cy - s, cx + s, cy + s)

    top, bottom = bright[0].min(), bright[0].max()
    left, right = bright[1].min(), bright[1].max()

    bird_h = bottom - top
    bird_w = right - left
    pad_h = int(bird_h * padding_factor)
    pad_w = int(bird_w * padding_factor)

    min_size = 100
    pad_h = max(pad_h, min_size)
    pad_w = max(pad_w, min_size)

    h, w = arr.shape
    left = max(0, left - pad_w)
    top = max(0, top - pad_h)
    right = min(w, right + pad_w)
    bottom = min(h, bottom + pad_h)

    # Make square
    cx = (left + right) // 2
    cy = (top + bottom) // 2
    half = max(right - left, bottom - top) // 2
    left = max(0, cx - half)
    right = min(w, cx + half)
    top = max(0, cy - half)
    bottom = min(h, cy + half)

    return (left, top, right, bottom)


for dist_label, orig_f, sobel_f, cropA_f, cropB_f in DISTANCES:
    # Original — resize
    img = Image.open(os.path.join(BASE, orig_f)).convert("RGB")
    img = resize_to_width(img, WEB_W)
    img.save(os.path.join(OUT, f"orig_{dist_label}.jpg"), "JPEG", quality=85)
    print(f"  orig_{dist_label}.jpg  {img.size}")

    # Sobel — resize
    img = Image.open(os.path.join(BASE, sobel_f)).convert("RGB")
    img = resize_to_width(img, WEB_W)
    img.save(os.path.join(OUT, f"sobel_{dist_label}.jpg"), "JPEG", quality=85)
    print(f"  sobel_{dist_label}.jpg {img.size}")

    # Crop A — tight crop then resize
    img = Image.open(os.path.join(BASE, cropA_f)).convert("RGB")
    bbox = find_bird_bbox(img)
    img = img.crop(bbox)
    img = resize_to_width(img, WEB_W)
    img.save(os.path.join(OUT, f"cropA_{dist_label}.jpg"), "JPEG", quality=85)
    print(f"  cropA_{dist_label}.jpg {img.size}")

    # Crop B — tight crop then resize
    img = Image.open(os.path.join(BASE, cropB_f)).convert("RGB")
    bbox = find_bird_bbox(img)
    img = img.crop(bbox)
    img = resize_to_width(img, WEB_W)
    img.save(os.path.join(OUT, f"cropB_{dist_label}.jpg"), "JPEG", quality=85)
    print(f"  cropB_{dist_label}.jpg {img.size}")

print("Done!")
