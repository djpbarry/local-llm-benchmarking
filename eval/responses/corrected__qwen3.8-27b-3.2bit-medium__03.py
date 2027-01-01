import numpy as np
import matplotlib.pyplot as plt
from scipy import ndimage

# ------------------------------------------------------------------
# 1. Segment nuclei with a simple grey-level threshold (Otsu)
# ------------------------------------------------------------------
nuc   = img[..., 0]                      # Nuclear (Hoechst) channel only
thr   = ndimage.threshold_otsu(nuc)      # Automatic Otsu threshold
mask  = nuc > thr                        # Binary mask: True = nucleus

# ------------------------------------------------------------------
# 2. Count cells via connected-component labelling
# ------------------------------------------------------------------
MIN_AREA = 10                            # discard specks smaller than this (px)
labeled, n_total = ndimage.label(mask)   # label each connected region
sizes = ndimage.sum(mask, labeled, index=np.arange(1, n_total + 1))
n_cells = int(np.sum(sizes >= MIN_AREA)) # count only real nuclei

# ------------------------------------------------------------------
# 3. Overlay: original multichannel image + red contours of nuclei
# ------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(10, 8))
ax.imshow(img, cmap='viridis')           # all four channels as RGB(A)
ax.contour(mask, levels=[0.5],
           colors='red', linewidths=1.2) # outline every detected nucleus
ax.set_title(f"Detected cells: {n_cells}")
plt.tight_layout()
plt.show()

# ------------------------------------------------------------------
# 4. Markdown summary table
# ------------------------------------------------------------------
notes = "Touching/overlapping nuclei are counted as a single object."
print(f"""
| Filename | Thresholding method | Threshold value | Number of cells | Notes |
|----------|--------------------|-----------------|-----------------|-------|
| {filename} | Otsu's method | {thr:.1f} | {n_cells} | {notes} |
""")
