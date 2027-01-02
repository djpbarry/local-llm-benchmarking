# =========================================================================
# Cell counting via nuclear channel segmentation
# =========================================================================

import numpy as np
import matplotlib.pyplot as plt
from skimage.filters import threshold_otsu   # Otsu: standard grey-level threshold
from skimage.measure import label             # label connected components

# --- 1. Isolate the nuclear (Hoechst) channel (index 0 of the last axis) ---
nuclear = img[:, :, 0]

# --- 2. Compute Otsu's threshold (simple grey-level thresholding) ---
thresh = threshold_otsu(nuclear)

# --- 3. Binarise: pixels above the threshold are "cell" (foreground) ---
binary = nuclear > thresh

# --- 4. Label each connected component → one label per cell ---
labels = label(binary)
num_cells = labels.max()   # labels are 1-based; background is 0

# --- 5. Overlay: nuclear channel (grey) + segmentation (red) ---
fig, ax = plt.subplots(figsize=(10, 7))
ax.imshow(nuclear, cmap="gray")              # base: Hoechst channel
ax.imshow(binary, cmap="Reds", alpha=0.35)   # overlay: segmented nuclei
ax.set_title(f"Segmented nuclei – {num_cells} cells")
ax.axis("off")
plt.tight_layout()
plt.show()

# --- 6. Markdown summary table ---
print(f"| Input filename | Thresholding method | Thresholding value | Number of cells | Notes |")
print(f"|---|---|---|---|---|")
print(f"| `{filename}` | Otsu's method | {thresh:.1f} (grey-level) | {num_cells} | Hoechst channel (ch. 0) used for segmentation |")
