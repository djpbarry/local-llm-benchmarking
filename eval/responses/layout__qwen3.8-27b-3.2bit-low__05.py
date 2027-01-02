import numpy as np
import matplotlib.pyplot as plt
from skimage.filters import threshold_otsu
from skimage.measure import label, regionprops

# ── 1. Extract the nuclear (Hoechst) channel ──────────────────────────────
nuclei = img[:, :, 0]

# ── 2. Simple grey-level thresholding (Otsu's method) ─────────────────────
# Otsu automatically picks the threshold that maximises between-class variance
thresh = threshold_otsu(nuclei)
mask = nuclei > thresh

# ── 3. Label connected components and remove noise ─────────────────────────
# Each connected component in the binary mask = one candidate cell
labeled = label(mask)
regions = regionprops(labeled)

# Discard tiny blobs (< 10 px) that are likely artefacts / background noise
MIN_AREA = 10
valid_labels = [r.label for r in regions if r.area >= MIN_AREA]
n_cells = len(valid_labels)

# Rebuild a clean mask containing only the valid (cell) labels
clean_mask = np.isin(labeled, valid_labels)

# ── 4. Visualise: overlay segmentation on the nuclear channel ─────────────
fig, ax = plt.subplots(figsize=(8, 6))
ax.imshow(nuclei, cmap="gray")                          # original nuclear channel
ax.imshow(clean_mask, cmap="autumn", alpha=0.5)        # coloured overlay
ax.set_title(f"Segmented nuclei – {n_cells} cells detected")
ax.axis("off")
plt.tight_layout()
plt.show()

# ── 5. Markdown summary table ─────────────────────────────────────────────
notes = f"Min-area filter: {MIN_AREA} px; {len(regions) - n_cells} small blob(s) removed"
print(f"""
| Input filename | Thresholding method | Threshold value | Number of cells | Notes |
|:---|:---|:---|:---|:---|
| {filename} | Otsu | {thresh:.1f} | {n_cells} | {notes} |
""")
