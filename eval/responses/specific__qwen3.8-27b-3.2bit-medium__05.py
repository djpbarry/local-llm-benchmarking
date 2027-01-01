import numpy as np
import matplotlib.pyplot as plt
from skimage.filters import threshold_otsu
from skimage.measure import label, regionprops

# ── User-set filename (change to match your file) ──────────────────────────
filename = "cells.tif"

# ── Extract the nuclear (Hoechst) channel ───────────────────────────────────
# img is expected to be a 4-channel array; handle both common orientations:
#   (channels, H, W)  →  channel 0 is a 2-D slice
#   (H, W, channels)  →  channel 0 is a 2-D slice along the last axis
nuclei = img[0] if img.ndim == 3 and img.shape[0] == 4 else img[..., 0]

# ── Simple grey-level thresholding via Otsu's method ────────────────────────
thresh = threshold_otsu(nuclei)   # Otsu automatically picks the optimum level
mask   = nuclei > thresh           # binary mask: True = nucleus, False = background

# ── Count cells with connected-component labelling ──────────────────────────
labeled = label(mask)             # each connected white region gets a unique ID
n_cells = labeled.max()           # max label == number of distinct cells (0 means none)

# ── Overlay: original nuclei (grey) with colour-coded cell regions ───────────
fig, ax = plt.subplots(figsize=(8, 8))
ax.imshow(nuclei, cmap="gray")                       # base: Hoechst intensity
ax.imshow(labeled, cmap="nipy_spectral", alpha=0.4)  # overlay: one colour per cell
ax.set_title(f"Segmented cells on Hoechst  (n = {n_cells})")
ax.axis("off")
plt.tight_layout()
plt.show()

# ── Markdown summary table ───────────────────────────────────────────────────
notes = "Otsu threshold applied to Hoechst channel; connected-component labelling (4-connectivity)"
table = (
    f"| Input filename | Thresholding method | Thresholding value | Number of cells | Notes |\n"
    f"|---|---|---|---|---|\n"
    f"| {filename} | Otsu (grey-level) | {thresh:.2f} | {n_cells} | {notes} |\n"
)
print(table)
