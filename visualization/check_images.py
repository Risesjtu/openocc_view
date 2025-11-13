"""
Check if generated images are blank
"""
import os
import numpy as np
from PIL import Image

output_dir = '/home/gdp/code/OpenOccupancy/visualization/outputs'
png_files = [f for f in os.listdir(output_dir) if f.endswith('.png')]

print(f"Found {len(png_files)} PNG files\n")

for png_file in sorted(png_files):
    filepath = os.path.join(output_dir, png_file)
    img = Image.open(filepath)
    img_array = np.array(img)
    
    print(f"File: {png_file}")
    print(f"  Size: {os.path.getsize(filepath)} bytes")
    print(f"  Dimensions: {img.size}")
    print(f"  Mode: {img.mode}")
    print(f"  Array shape: {img_array.shape}")
    print(f"  Array dtype: {img_array.dtype}")
    print(f"  Pixel value range: [{img_array.min()}, {img_array.max()}]")
    print(f"  Unique values: {len(np.unique(img_array))}")
    print(f"  Mean: {img_array.mean():.2f}")
    
    # Check if image is blank (all pixels same color)
    if len(np.unique(img_array)) == 1:
        print(f"  ⚠️  WARNING: Image appears to be BLANK (all pixels are {img_array.flat[0]})")
    else:
        print(f"  ✓ Image has content")
    print()
