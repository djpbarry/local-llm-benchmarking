# Single Jupyter cell: `img` and `filename` are already defined.

import numpy as np
import matplotlib.pyplot as plt
import scipy.ndimage as ndi
import skimage.filters as skf
from IPython.display import Markdown, display

# Use only the nuclear channel (Hoechst) for segmentation.
nuclei = img[..., 0].astype(float)

# Simple grey-level thresholding: use Otsu's method to choose the threshold.
threshold = skf.threshold_otsu(nuclei)
mask = nuclei > threshold

# Count connected nuclear blobs as cells.
# 8-connected labelling is used so diagonally touching pixels are joined.
labels, n_cells = ndi.label(mask, np.ones((3, 3)))
n_cells = int(n_cells)

# Make an RGB display image from the fluorescence channels:
# red = actin, green = tubulin, blue = nuclei.
# YAP/TAZ is not shown to keep the overlay simple.
rgb = img[..., [2, 1, 0]].astype(float)
rgb = rgb / (rgb.max(axis=(0, 1), keepdims=True) + 1e-12)

# Overlay the segmented cells on the original image.
fig, ax = plt.subplots(figsize=(10, 8))
ax.imshow(rgb)                                # original fluorescence image
ax.imshow(labels, alpha=0.35, cmap='viridis') # semi-transparent labelled cells
ax.set_title(f"Segmented cells: {n_cells}")
ax.axis("off")
plt.show()

# Markdown table with the required information.
md = f"""
| Input filename | Thresholding method | Thresholding value | Number of cells | Notes |
|---|---|---|---|---|
| {filename} | Otsu grey-level thresholding | {threshold:.1f} | {n_cells} | Thresholding applied to the nuclei channel only. Touching nuclei may be merged and therefore undercounted. RGB display uses channels 2, 1, 0; YAP/TAZ is not shown. |
"""

display(Markdown(md))
