# =============================================================================
# CELL COUNTING VIA NUCLEAR SEGMENTATION
# =============================================================================
# This script segments and counts cells in a 4-channel fluorescence image
# using simple grey-level (Otsu) thresholding on the Hoechst (nuclear) channel.
#
# Expected image shape: (4, H, W) or (H, W, 4)
#   Channel 0: Nuclei (Hoechst)
#   Channel 1: Tubulin
#   Channel 2: Actin (Phalloidin)
#   Channel 3: YAP/TAZ
# =============================================================================

# --- Imports -----------------------------------------------------------------
import numpy as np
import matplotlib.pyplot as plt
from skimage import filters, measure
import pandas as pd

# --- Extract the nuclear (Hoechst) channel -----------------------------------
# Handle both common axis orderings for multichannel TIFs
if img.ndim == 3 and img.shape[0] == 4:
    nuclei = img[0]          # shape is (C, H, W) → first channel is nuclei
else:
    nuclei = img[:, :, 0]    # shape is (H, W, C) → last axis is channels

# --- Simple grey-level thresholding (Otsu's method) --------------------------
# Otsu automatically finds the optimal threshold that minimises intra-class
# variance, which works well for separating bright nuclei from dark background.
threshold = filters.threshold_otsu(nuclei)   # scalar threshold value
binary = nuclei > threshold                  # binary mask: True = nucleus

# --- Label connected components ----------------------------------------------
# Each connected region in the binary mask is assumed to be one cell nucleus.
labeled = measure.label(binary)
n_cells = labeled.max()                      # total number of labelled objects

# --- Overlay: segmented cells on the original nuclei channel -----------------
fig, axes = plt.subplots(1, 2, figsize=(12, 5))

# Panel 1: binary segmentation mask
axes[0].imshow(binary, cmap='gray')
axes[0].set_title(f"Binary Mask (Otsu threshold = {threshold:.1f})")
axes[0].axis('off')

# Panel 2: overlay of cell contours on the nuclei channel
axes[1].imshow(nuclei, cmap='gray')
# Draw the outer boundary of each segmented cell in red
contours = measure.find_contours(binary, 0.5)  # 0.5 = mid-level of binary
for c in contours:
    axes[1].plot(c[:, 1], c[:, 0], 'r-', linewidth=1.5)
# Mark the centroid of each cell with a small green dot
# NOTE: the correct scikit-image function is measure.center_of_mass,
#       NOT measure.centroids (which does not exist).
centroids = measure.center_of_mass(binary, labeled)  # list of (row, col) tuples
axes[1].scatter(
    [c[1] for c in centroids],   # column (x-axis)
    [c[0] for c in centroids],   # row (y-axis)
    c='lime', s=10, zorder=5
)
axes[1].set_title(f"Segmented Cells (n = {n_cells})")
axes[1].axis('off')

plt.tight_layout()
plt.show()

# --- Summary table in markdown format ----------------------------------------
df = pd.DataFrame([{
    "Input filename":      filename,
    "Thresholding method": "Otsu's method",
    "Thresholding value":  f"{threshold:.2f}",
    "Number of cells":     n_cells,
    "Notes":               (
        "Grey-level Otsu threshold applied to Hoechst channel (ch. 0). "
        f"Binary mask shape: {binary.shape}. "
        "Each connected component counted as one cell. "
        "Tight or overlapping nuclei may be undercounted."
    )
}])
# Displaying the last expression in a Jupyter cell renders it as a nice table
df
