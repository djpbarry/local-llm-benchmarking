# Import required libraries
import numpy as np
import matplotlib.pyplot as plt
from skimage import filters, measure

# Store the input filename (already defined in the notebook where img is loaded)
filename = "cells.tif"  # <-- set this to your actual filename

# Extract the nuclear channel (channel index 0 = Hoechst)
nuclear = img[0]

# Apply Otsu's grey-level thresholding to find the optimal threshold
threshold = filters.threshold_otsu(nuclear)

# Create a binary mask: pixels above threshold belong to nuclei
binary = nuclear > threshold

# Label each connected component (each blob = one cell)
labeled = measure.label(binary)

# Count the number of cells (label 0 = background, so max label = count)
num_cells = labeled.max()

# --- Overlay: nuclear channel with segmented cell boundaries ---
fig, axes = plt.subplots(1, 3, figsize=(15, 5))

# Panel 1: raw nuclear channel
axes[0].imshow(nuclear, cmap="gray")
axes[0].set_title("Nuclear channel (Hoechst)")

# Panel 2: binary segmentation mask
axes[1].imshow(binary, cmap="gray")
axes[1].set_title(f"Thresholded mask (T={threshold:.1f})")

# Panel 3: overlay – nuclear image with coloured cell labels on top
axes[2].imshow(nuclear, cmap="gray")
overlay = plt.cm.tab10(labeled / (num_cells + 1))  # normalise label IDs to 0–1
overlay[..., 0:3] *= 0.5  # reduce opacity of the colour overlay
axes[2].imshow(overlay, alpha=0.5)
axes[2].set_title(f"Overlay: {num_cells} cells")

plt.tight_layout()
plt.show()

# --- Markdown table with results ---
notes = "Otsu threshold applied to Hoechst channel; 1 label per cell"
table = f"""
| Parameter            | Value              |
|----------------------|--------------------|
| Input filename       | `{filename}`       |
| Thresholding method  | Otsu's method      |
| Thresholding value   | {threshold:.1f}    |
| Number of cells      | {num_cells}        |
| Notes                | {notes}            |
"""
print(table)
