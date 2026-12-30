import numpy as np
from skimage.filters import threshold_otsu
from skimage.exposure import rescale_intensity
from scipy import ndimage
import matplotlib.pyplot as plt

# ── Segmentation ──────────────────────────────────────────────────────

# Extract the nuclear (Hoechst) channel
nuc = img[..., 0]

# Otsu's method: automatically picks the threshold that minimises
# intra-class variance (i.e. best separates bright nuclei from dark background)
thresh = threshold_otsu(nuc)

# Binarise – pixels brighter than the threshold are considered nuclear
mask = nuc > thresh

# Erode a few iterations to break thin bridges between touching nuclei
mask = ndimage.binary_erosion(mask, iterations=2)

# Connected-component labelling: each unique label = one cell
labeled, n_cells = ndimage.label(mask)

# ── Overlay ───────────────────────────────────────────────────────────

# Rescale the (likely 16-bit) nuclear channel to 0–255 for display
nuc_disp = rescale_intensity(nuc, out_range=(0, 255)).astype(np.uint8)

# Build a pseudo-colour overlay:
#   Red channel   → original nuclear intensity
#   Green channel → segmentation mask (binary)
# Where both are present the colour is yellow; nucleus-only is red; mask-only is green
overlay = np.zeros(nuc.shape + (3,), dtype=np.uint8)
overlay[..., 0] = nuc_disp            # red = original signal
overlay[..., 1] = (labeled > 0) * 255  # green = segmented cells

plt.figure(figsize=(12, 8))
plt.imshow(overlay)
plt.title(f"Cell segmentation overlay — {n_cells} cells detected")
plt.axis("off")
plt.tight_layout()
plt.show()

# ── Results table ─────────────────────────────────────────────────────

print(f"""
| Input filename | Thresholding method | Threshold value | Number of cells | Notes |
|---|---|---|---|---|
| {filename} | Otsu | {thresh:.1f} | {n_cells} | 2-iteration binary erosion applied to separate touching nuclei; touching pairs may still be undercounted |
""")
