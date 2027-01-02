import numpy as np
from scipy import ndimage
from skimage.filters import threshold_otsu
import matplotlib.pyplot as plt

# Filename (set this to your actual file path)
filename = "cells.tif"

# Extract the nuclear channel (index 0 = Hoechst)
nuclei = img[:, :, 0]

# Apply Otsu's thresholding to separate nuclei from background
thresh = threshold_otsu(nuclei)
binary = nuclei > thresh

# Label connected components (each component = one cell nucleus)
labeled, num_cells = ndimage.label(binary)

# --- Overlay: nuclei in grey, segmented cells in red ---
fig, ax = plt.subplots(figsize=(10, 7))
ax.imshow(nuclei, cmap='gray')            # background: nuclear channel
ax.imshow(labeled, cmap='Reds', alpha=0.4) # overlay: segmented cells
ax.set_title(f"Segmented nuclei ({num_cells} cells)")
ax.axis('off')
plt.show()

# --- Markdown summary table ---
print(f"| Input filename | Thresholding method | Thresholding value | Number of cells | Notes |")
print(f"|---|---|---|---|---|")
print(f"| {filename} | Otsu | {thresh:.2f} | {num_cells} | Channel 0 (Hoechst), {nuclei.shape[0]}×{nuclei.shape[1]} px |")
