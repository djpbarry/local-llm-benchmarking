import numpy as np
from scipy import ndimage
from skimage.filters import threshold_otsu
from skimage.feature import peak_local_max
from skimage.segmentation import watershed
from skimage.color import label2rgb
import matplotlib.pyplot as plt

# ── Extract the nuclear (Hoechst) channel ──────────────────────────────
nuclei = img[..., 0]

# ── Simple grey-level thresholding (Otsu's method) ─────────────────────
# Otsu automatically picks the threshold that minimises intra-class variance
thresh = threshold_otsu(nuclei)
binary = nuclei > thresh

# ── Separate touching nuclei with a marker-controlled watershed ────────
# 1) Distance transform: each pixel gets the distance to the nearest background
distance = ndimage.distance_transform_edt(binary)

# 2) Find one local maximum per nucleus (the "seed" for watershed)
#    min_distance prevents multiple peaks within a single nucleus
coords = peak_local_max(distance, min_distance=10, threshold_rel=0.2)
mask = np.zeros(distance.shape, dtype=bool)
mask[tuple(coords.T)] = True
markers, _ = ndimage.label(mask)

# 3) Watershed: flood from each marker outward, bounded by the binary mask
labels = watershed(-distance, markers, mask=binary)

# ── Count the cells ─────────────────────────────────────────────────────
n_cells = labels.max()

# ── Overlay: colour the segmentations on top of the original image ─────
# Use the first 3 channels (nuclei, tubulin, actin) as the RGB background
overlay = label2rgb(labels, image=img[..., :3], bg_label=0, alpha=0.5)

plt.figure(figsize=(10, 8))
plt.imshow(overlay)
plt.title(f"Segmented nuclei: {n_cells} cells")
plt.axis("off")
plt.tight_layout()
plt.show()

# ── Markdown summary table ──────────────────────────────────────────────
print(f"| Input filename | Thresholding method | Thresholding value | Number of cells | Notes |")
print(f"|---|---|---|---|---|")
print(f"| {filename} | Otsu | {thresh:.1f} | {n_cells} | "
      f"Watershed with {n_cells} markers (min_distance=10 px) to split touching nuclei |")
