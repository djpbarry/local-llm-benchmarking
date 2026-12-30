# Imports
import numpy as np
import matplotlib.pyplot as plt
from skimage.filters import threshold_otsu
from skimage.measure import label
from scipy.ndimage import binary_fill_holes
from IPython.display import Markdown, display

# Use the filename variable if it is already defined in the notebook.
filename = filename if 'filename' in globals() else "unknown"

# Convert the loaded image to a NumPy array.
img = np.asarray(img)

# Arrange the image as (Y, X, C), assuming the four channels are:
# 0 = nuclei, 1 = tubulin, 2 = actin, 3 = YAP/TAZ.
if img.ndim == 3 and img.shape[0] == 4 and img.shape[-1] != 4:
    channels = np.moveaxis(img, 0, -1)   # (C, Y, X) -> (Y, X, C)
else:
    channels = img                       # assume already (Y, X, C)

# Nuclear/Hoechst channel.
nuclei = channels[..., 0]

# Simple global grey-level threshold using Otsu's method.
threshold = threshold_otsu(nuclei)

# Binary mask of nuclei. Fill holes before counting connected components.
mask = binary_fill_holes(nuclei > threshold)

# Count cells as connected components.
# This assumes one nucleus corresponds to one cell.
n_cells = int(label(mask).max())

# Helper: scale an image channel to 0-1 for display.
def norm01(a):
    a = a.astype(float)
    return (a - a.min()) / (a.max() - a.min() + 1e-12)

# Create a colour composite of the original image for display.
# Colour mapping: nuclei = blue, tubulin = green, actin = red, YAP/TAZ = yellow.
rgb = np.zeros((*nuclei.shape, 3), dtype=float)

rgb[..., 2] = norm01(channels[..., 0])      # blue: nuclei
rgb[..., 1] = norm01(channels[..., 1])      # green: tubulin
rgb[..., 0] = norm01(channels[..., 2])      # red: actin

# YAP/TAZ is shown as yellow by adding it to both red and green.
yap = norm01(channels[..., 3])
rgb[..., 0] += yap
rgb[..., 1] += yap

# Keep display values within the valid 0-1 range.
rgb = np.clip(rgb, 0.0, 1.0)

# Display the original image with segmented cell outlines.
fig, ax = plt.subplots(figsize=(8, 8))
ax.imshow(rgb)

# Only draw contours if at least one cell was detected.
if n_cells > 0:
    ax.contour(mask, levels=[0.5], colors="red", linewidths=1.0)

ax.set_title(f"Segmented cells: {filename}")
ax.axis("off")
plt.tight_layout()
plt.show()

# Notes for the markdown table.
notes = (
    "Assumes one nucleus per cell. Channel 0 was thresholded globally with Otsu "
    "grey-level thresholding. Connected components were counted after hole-filling. "
    "No size filtering was applied. Touching nuclei may be counted as one."
)

# Render the required markdown table in the notebook.
display(Markdown(f"""
| Input filename | Thresholding method used | Thresholding value used | Number of cells | Notes |
|---|---|---|---|---|
| {filename} | Otsu (global grey-level) | {threshold:.2f} | {n_cells} | {notes} |
"""))
