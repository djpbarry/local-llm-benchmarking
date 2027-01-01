# --- Imports ---
import numpy as np
from scipy import ndimage
from skimage.filters import threshold_otsu   # <-- fixed: Otsu lives in scikit-image, not scipy
import matplotlib.pyplot as plt

# --- Extract the nuclear channel (Hoechst = channel 0) ---
# img is expected to have shape (4, H, W) as loaded from a multichannel TIF
nuclear = img[0]

# --- Simple grey-level thresholding (Otsu's method) ---
# Otsu automatically picks the threshold that maximises between-class variance
threshold = threshold_otsu(nuclear)
binary = nuclear > threshold

# Light morphological cleanup: remove tiny noise specks before counting
binary = ndimage.binary_opening(binary, iterations=2)

# --- Label connected components → each blob is one nucleus/cell ---
labeled, num_cells = ndimage.label(binary)

# --- Overlay: nuclear channel + segmentation mask in a contrasting colour ---
fig, ax = plt.subplots(figsize=(8, 8))
ax.imshow(nuclear, cmap='gray')                       # base image
ax.imshow(binary, cmap='autumn', alpha=0.5)           # segmentation overlay
ax.set_title(f"Segmented cells: {num_cells}")
ax.axis('off')
plt.tight_layout()
plt.show()

# --- Markdown summary table ---
notes = "Otsu threshold on Hoechst channel; morphological opening (2 iters) to remove noise."
table = f"""| Field | Value |
|---|---|
| **Input filename** | `{filename}` |
| **Thresholding method** | Otsu (skimage.filters.threshold_otsu) |
| **Thresholding value** | {threshold:.1f} |
| **Number of cells** | {num_cells} |
| **Notes** | {notes} |"""
print(table)
