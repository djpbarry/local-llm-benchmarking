# --- imports -----------------------------------------------------------
from skimage.filters import threshold_otsu    # Otsu threshold (skimage.filters)
from skimage.measure import label             # connected-component labelling
import matplotlib.pyplot as plt
import numpy as np

# --- segmentation -------------------------------------------------------
nuclei = img[..., 0]          # extract the Hoechst (nuclear) channel

# Otsu's method picks the threshold automatically from the histogram
thresh = threshold_otsu(nuclei)

# Simple binary mask: pixels brighter than the threshold are "nucleus"
binary = nuclei > thresh

# Each connected white blob = one cell (nucleus)
labeled = label(binary)
n_cells = labeled.max()       # .max() gives the number of distinct labels

# --- overlay -------------------------------------------------------------
# Start from a copy of the original image (use first 3 channels as RGB)
overlay = img[..., :3].copy().astype(np.uint8)

# Paint every segmented nucleus pixel bright cyan so it stands out
mask = labeled > 0
overlay[mask, 0] = 0          # no red
overlay[mask, 1] = 255        # full green
overlay[mask, 2] = 255        # full blue  → cyan

# --- display -------------------------------------------------------------
fig, axes = plt.subplots(1, 2, figsize=(13, 5))
axes[0].imshow(img[..., :3])
axes[0].set_title(f"Original ({filename})")
axes[0].axis("off")
axes[1].imshow(overlay)
axes[1].set_title(f"Segmented nuclei (n = {n_cells})")
axes[1].axis("off")
plt.tight_layout()
plt.show()

# --- results table -------------------------------------------------------
print(f"""
| Input filename | Thresholding method | Threshold value | Number of cells | Notes |
|---|---|---|---|---|
| {filename} | Otsu | {thresh:.1f} | {n_cells} | Some nuclei are touching; a single threshold may merge them. A watershed or distance-based split could be added for finer counting. |
""")
