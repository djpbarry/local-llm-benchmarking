# filename is expected to already be defined in the notebook
try:
    _ = filename
except NameError:
    filename = "image.tif"

import numpy as np
import matplotlib.pyplot as plt
from skimage.filters import threshold_otsu
from skimage import measure
from IPython.display import display, Markdown

# Convert the loaded image to a NumPy array
img = np.asarray(img)

# Select the Hoechst/nuclear channel, assumed to be channel 0
if img.ndim == 3 and img.shape[0] == 4:
    # Image stored as (channels, height, width)
    nuc = img[0]
elif img.ndim == 3 and img.shape[-1] == 4:
    # Image stored as (height, width, channels)
    nuc = img[..., 0]
else:
    # Assume img is already a single 2D image
    nuc = img

# Use floating-point values for thresholding and plotting
nuc = nuc.astype(float)

# Simple global grey-level thresholding using Otsu's method
threshold = threshold_otsu(nuc)

# Create a binary mask: pixels brighter than the threshold are nucleus
mask = nuc > threshold

# Count cells as connected components in the binary mask.
# In 2D images, connectivity=2 corresponds to 8-connectivity.
labels, n_cells = measure.label(mask, connectivity=2)

# Overlay the segmented cells on the nuclear channel
plt.figure(figsize=(8, 8))
plt.imshow(nuc, cmap="gray")
if n_cells > 0:
    plt.imshow(np.ma.masked_equal(labels, 0), alpha=0.5, cmap="viridis")
plt.title(f"Segmented cells: {n_cells}")
plt.axis("off")
plt.show()

# Build the required Markdown output table
notes = ("Channel 0 (Hoechst) used; Otsu global grey-level threshold; "
         "connected components counted; no size filtering.")
table = f"""
| Input filename | Thresholding method used | Thresholding value used | Number of cells | Notes |
|---|---|---|---|---|
| {filename} | Otsu global grey-level threshold | {threshold:.2f} | {n_cells} | {notes} |
"""

# Display the table in the notebook
display(Markdown(table))
