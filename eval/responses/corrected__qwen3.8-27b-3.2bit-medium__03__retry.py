import numpy as np
import matplotlib.pyplot as plt
from scipy import ndimage

# ------------------------------------------------------------------
# 1. Segment nuclei with a simple grey-level threshold (Otsu)
# ------------------------------------------------------------------
nuc = img[..., 0]  # Nuclear (Hoechst) channel

# Otsu's threshold computed manually with NumPy (avoids scipy version issue)
hist, _ = np.histogram(nuc, bins=256, range=(0, 256))
total   = hist.sum()                       # total pixel count
cumsum  = hist.cumsum()                    # cumulative pixel count per level
cummean = (np.arange(256) * hist).cumsum() # cumulative sum of pixel values
mean    = cummean[-1] / total              # global image mean
var     = (cumsum * mean - cummean) ** 2 / (cumsum * (total - cumsum))
var[0] = 0   # boundary levels are invalid
var[-1] = 0
thr = float(np.argmax(var))                # threshold = level maximising inter-class variance

mask = nuc > thr  # binary mask: True = nucleus

# ------------------------------------------------------------------
# 2. Count cells via connected-component labelling
# ------------------------------------------------------------------
MIN_AREA = 10                              # discard specks smaller than this (px)
labeled, n_total = ndimage.label(mask)    # label each connected bright region
sizes = ndimage.sum(mask, labeled, index=np.arange(1, n_total + 1))
n_cells = int(np.sum(sizes >= MIN_AREA))  # count only regions of real size

# ------------------------------------------------------------------
# 3. Overlay: original multichannel image + red contours of nuclei
# ------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(10, 8))
ax.imshow(img, cmap='viridis')            # all four channels
ax.contour(mask, levels=[0.5],
           colors='red', linewidths=1.2)  # outline every detected nucleus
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
