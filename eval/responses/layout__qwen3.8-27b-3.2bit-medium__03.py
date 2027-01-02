# Cell counting via nuclear-channel thresholding
# Assumes `img` is already loaded: shape (501, 667, 4), channels = [Hoechst, Tubulin, Actin, YAP/TAZ]

import numpy as np
from skimage.filters import threshold_otsu   # simple, automatic grey-level threshold
from skimage.measure import label              # connected-component labelling
import matplotlib.pyplot as plt

# --- Parameters / metadata -------------------------------------------------
filename = "cells.tif"          # name of the input TIF file
channel = 0                     # 0 = Nuclei (Hoechst)

# --- Extract the nuclear channel --------------------------------------------
nuc = img[:, :, channel]       # 2D grayscale array (501, 667)

# --- Thresholding (Otsu: automatic, no user-tuning needed) ------------------
thresh_val = threshold_otsu(nuc)         # returns a single float threshold
binary = nuc > thresh_val                # 2D boolean mask: True = nucleus

# --- Count cells = number of connected components in the binary mask --------
labels = label(binary)                   # integer array; each unique label = one cell
n_cells = labels.max()                   # max label id == total number of cells

# --- Visualisation: nuclear channel + colour overlay of segments ------------
fig, ax = plt.subplots(figsize=(7, 5))
ax.imshow(nuc, cmap="gray")              # grayscale nuclear channel as base
ax.imshow(labels, alpha=0.45)            # colour-coded segments on top
ax.set_title(f"Segmented cells (n = {n_cells})")
ax.axis("off")
plt.tight_layout()
plt.show()

# --- Markdown summary table -------------------------------------------------
notes = (f"Otsu threshold applied to Hoechst channel; "
         f"{n_cells} connected components; "
         f"binary mask shape {binary.shape}")

print(f"""
| Input filename | Thresholding method | Thresholding value | Number of cells | Notes |
|:---|:---|:---|:---|:---|
| `{filename}` | Otsu | {thresh_val:.1f} | {n_cells} | {notes} |
""")
