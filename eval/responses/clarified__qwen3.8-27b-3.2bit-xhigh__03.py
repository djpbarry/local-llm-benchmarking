# Import libraries needed for thresholding, counting, and plotting
import numpy as np
import matplotlib.pyplot as plt
from skimage.filters import threshold_otsu
from scipy.ndimage import label

# Ensure a filename variable exists for the table
# Use the existing notebook variable if present, otherwise use a placeholder
if "filename" not in globals():
    filename = "image.tif"

# Make sure the image is a NumPy array
img = np.asarray(img)

# Select the nuclear channel, assumed to be channel 0
# Handles both (channels, height, width) and (height, width, channels) layouts
if img.ndim == 3:
    nuclei = img[0] if img.shape[0] == 4 else img[..., 0]
else:
    nuclei = img

# Simple grey-level thresholding using Otsu's method
threshold = threshold_otsu(nuclei)

# Create a binary mask: pixels brighter than the threshold are nuclei
cell_mask = nuclei > threshold

# Count connected components; each component is counted as one cell
_, n_cells = label(cell_mask)

# Overlay the segmented cells on the nuclear channel
fig, ax = plt.subplots(figsize=(8, 8))
ax.imshow(nuclei, cmap="gray")                # original nuclear image
ax.imshow(cell_mask, cmap="Reds", alpha=0.3)  # segmentation overlay
ax.set_title(f"Segmented cells: {n_cells}")
ax.axis("off")
plt.show()

# Notes for the markdown table
notes = "Nuclear channel used; Otsu threshold; no size filtering; touching nuclei may merge."
if n_cells == 0:
    notes = "No cells detected; check image/channel/threshold."

# Build the required markdown table
markdown_table = f"""
| Input filename | Thresholding method used | Thresholding value used | Number of cells | Notes |
|---|---|---|---|---|
| {filename} | Otsu | {threshold:.3f} | {n_cells} | {notes} |
"""

# Print the table in markdown format
print(markdown_table)
