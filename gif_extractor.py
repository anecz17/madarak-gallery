from PIL import Image

# Open the GIF
with Image.open('0_Napkor_20250910_rise_scan_1_6.gif') as im:
    # Check if it's animated
    if im.is_animated:
        # Loop through each frame
        for i in range(im.n_frames):
            im.seek(i)
            # Save the current frame as a PNG
            im.save(f'frame_{i:03d}.png')   