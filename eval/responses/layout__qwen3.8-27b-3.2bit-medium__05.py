# ──────────────────────────────────────────────
# Cell counting via nuclear-channel thresholding
# Assumes:  img  – already-loaded TIF, shape (501, 667, 4)
#           filename – string holding the input file name
# ──────────────────────────────────────────────

import numpy as np
import matplotlib.pyplot as plt
from skimage.filters import threshold_otsu   # Otsu auto-threshold
from scipy.ndimage import label               # connected-component labelling

# ── 1. Extract the nuclear (Hoechst) channel ──
#    Channel order: 0=Hoechst, 1=Tubulin, 2=Actin, 3=YAP/TAZ
nuclear = img[:, :, 0]

# ── 2. Simple grey-level threshold (Otsu) ──
#    Otsu picks the threshold that maximises inter-class variance,
#    so no user-supplied value is needed.
thresh_value = threshold_otsu(nuclear)
mask = nuclear > thresh_value                  # True = cell nucleus

# ── 3. Count cells ──
#    Each connected component in the binary mask is one cell.
labeled, num_cells = label(mask)

# ── 4. Overlay: segmented cells on the original image ──
fig, ax = plt.subplots(figsize=(10, 7))
# Show all three non-nuclear channels as a pseudo-RGB for context
# (Tubulin→R, Actin→G, YAP/TAZ→B); nuclei stay in the overlay
rgb = np.stack([
    img[:, :, 1],   # Tubulin  → red
    img[:, :, 2],   # Actin    → green
    img[:, :, 3],   # YAP/TAZ  → blue
], axis=-1)
ax.imshow(rgb, cmap='gray')                    # grayscale composite
# Paint the segmentation labels over the image (transparent where no cell)
overlay = np.ma.masked_where(labeled == 0, labeled)
ax.imshow(overlay, cmap='nipy_spectral', alpha=0.35)
ax.set_title(f'Segmented nuclei (Otsu t = {thresh_value:.1f})  →  {num_cells} cells')
ax.axis('off')
plt.tight_layout()
plt.show()

# ── 5. Markdown summary table ──
print(f"""
| Input filename      | Thresholding method | Thresholding value | Number of cells | Notes                                                    |
|---------------------|---------------------|--------------------|-----------------|----------------------------------------------------------|
| `{filename}`         | Otsu                | {thresh_value:.1f} | {num_cells}     | 4-ch TIF; segmentation on ch 0 (Hoechst); no cleanup    |
""")
