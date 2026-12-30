import numpy as np
from skimage import measure
from skimage.filters import threshold_otsu
import matplotlib.pyplot as plt

# ------------------------------------------------------------------
# 1. EXTRACT NUCLEAR CHANNEL
#    Assume img has shape (H, W, 4); channel 0 = Hoechst (nuclei)
# ------------------------------------------------------------------
nuclei = img[:, :, 0]

# ------------------------------------------------------------------
# 2. THRESHOLDING (Otsu's method – automatic grey-level threshold)
# ------------------------------------------------------------------
thresh = threshold_otsu(nuclei)   # computes optimal threshold
binary = nuclei > thresh          # binary mask: True where nuclei are

# ------------------------------------------------------------------
# 3. COUNT CELLS via connected-component labelling
#    Each label = one nucleus (one cell)
# ------------------------------------------------------------------
labeled = measure.label(binary)   # integer label map
n_cells = labeled.max()           # number of unique labels = number of cells

# ------------------------------------------------------------------
# 4. OVERLAY: show nuclei channel with centroid markers
# ------------------------------------------------------------------
centroids = measure.centroids_of_label(labeled)  # (N, 2) array of (row, col)

fig, ax = plt.subplots(figsize=(8, 8))
ax.imshow(nuclei, cmap='gray')
ax.scatter(centroids[:, 1], centroids[:, 0], c='red', s=20, marker='+')
ax.set_title(f'Segmented nuclei ({n_cells} cells detected)', fontsize=12)
ax.axis('off')
plt.tight_layout()
plt.show()

# ------------------------------------------------------------------
# 5. RESULTS TABLE (markdown)
# ------------------------------------------------------------------
print(f"| Input filename | Thresholding method | Threshold value | Number of cells | Notes |")
print(f"|----------------|--------------------|-----------------|-----------------|-------|")
print(f"| {filename} | Otsu | {thresh:.2f} | {n_cells} | Channel 0 (Hoechst); no morphological cleanup applied |")
