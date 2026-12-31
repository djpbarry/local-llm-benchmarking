# Import required libraries
import numpy as np
import matplotlib.pyplot as plt
from skimage import measure
from skimage.filters import threshold_otsu

# Use the existing filename variable if present, otherwise create a placeholder
if 'filename' not in globals():
    filename = 'image.tif'

# Convert the loaded image to NumPy and remove any unnecessary singleton dimensions
img = np.squeeze(np.asarray(img))

# Extract the nuclear channel (Hoechst) and the remaining channels for display.
# This supports common (H, W, 4) and (4, H, W) channel layouts.
if img.ndim == 3 and img.shape[-1] == 4:
    nuclear = img[..., 0]          # Channel 1: Hoechst
    display = img[..., 1:4]        # Channels 2-4 for RGB display
else:
    nuclear = img[0]               # Assume channel-first layout: (4, H, W)
    display = np.moveaxis(img[1:4], 0, -1)

# Normalize the display channels to [0, 1] so they can be shown as an RGB image
display = np.stack([
    (display[..., i] - display[..., i].min()) /
    (display[..., i].max() - display[..., i].min() + 1e-12)
    for i in range(3)
], axis=-1)

# Simple grey-level thresholding on the nuclear channel using Otsu thresholding
# Guard against an empty or constant nuclear channel
if nuclear.max() > nuclear.min():
    threshold = threshold_otsu(nuclear)
else:
    threshold = nuclear.max() + 1.0   # No signal: set threshold above all values

# Create a binary mask of thresholded nuclear pixels
mask = nuclear > threshold

# Label connected components; each label is counted as one detected cell
labels = measure.label(mask, connectivity=3)   # 8-connected neighbourhood in 2D
cell_count = int(labels.max())                 # 0 if no cells are detected

# Overlay the segmented cell outlines on the original RGB image
fig, ax = plt.subplots(figsize=(8, 8))
ax.imshow(display)
ax.contour(mask, levels=[0.5], colors='magenta', linewidths=1)
ax.set_title(f"{cell_count} segmented cells")
ax.axis('off')
plt.show()

# Markdown summary table
notes = ("Otsu threshold on the Hoechst channel; RGB composite uses channels 2-4; "
         "no area filtering or morphological cleanup applied.")

print(f"""
| Input filename | Thresholding method | Thresholding value used | Number of cells | Notes |
|---|---|---|---|---|
| {filename} | Otsu | {threshold:.2f} | {cell_count} | {notes} |
""")
