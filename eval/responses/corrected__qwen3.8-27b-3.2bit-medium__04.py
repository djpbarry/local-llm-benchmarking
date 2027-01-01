# ── Imports ──────────────────────────────────────────────────────────────
import numpy as np
import matplotlib.pyplot as plt
from scipy import ndimage          # connected-component labelling
from skimage.filters import threshold_otsu  # automatic Otsu threshold

# ── 1. Segment the nuclei (Hoechst channel) ──────────────────────────────
nuc = img[..., 0]                          # 2-D nuclear channel

# Otsu's method picks the threshold that maximises between-class variance.
# It is a single grey-level value and requires no manual tuning.
threshold = threshold_otsu(nuc)

# Binarise: pixels brighter than the threshold are nuclear material.
mask = nuc > threshold

# ── 2. Clean up and count ─────────────────────────────────────────────────
# Label every connected region; discard specks smaller than min_size px².
min_size = 50                              # ignore tiny noise blobs
labeled, n_raw = ndimage.label(mask)
sizes = ndimage.sum(mask, labeled, range(1, n_raw + 1))
keep = np.where(sizes >= min_size)[0] + 1  # 1-indexed labels that survive
mask_clean = np.isin(labeled, keep)
num_cells  = len(keep)

# ── 3. Overlay: segmented cells drawn on the original image ──────────────
fig, ax = plt.subplots(figsize=(10, 8))
ax.imshow(img[..., :3])                    # RGB channels as the background
ax.imshow(mask_clean, cmap="nipy_spectral", alpha=0.45)  # coloured overlay
ax.set_title(f"Nuclear segmentation  (n = {num_cells})")
ax.axis("off")
plt.tight_layout()
plt.show()

# ── 4. Markdown results table ─────────────────────────────────────────────
notes = ("Otsu threshold on Hoechst channel; "
         "touching/overlapping nuclei are counted as a single object.")
print(f"""| Input filename       | Thresholding method | Thresholding value | Number of cells | Notes |
|----------------------|---------------------|--------------------|-----------------|-------|
| `{filename}`         | Otsu                | {threshold:.1f}          | {num_cells}             | {notes} |""")
