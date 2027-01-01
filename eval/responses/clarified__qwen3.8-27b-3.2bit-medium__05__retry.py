# ============================================================
# Cell counting via Otsu thresholding on the nuclear channel
# (No OpenCV – uses scikit-image and NumPy only)
# ============================================================

import numpy as np
import matplotlib.pyplot as plt
from skimage.filters import threshold_otsu
from skimage.measure import label
from skimage.segmentation import mark_boundaries

# -- 1. Extract the nuclear (Hoechst) channel --------------------
# img is a 4-channel array with shape (rows, cols, 4):
#   ch0: Nuclei (Hoechst), ch1: Tubulin, ch2: Actin, ch3: YAP/TAZ
nuclei = img[:, :, 0]

# -- 2. Segment nuclei with Otsu's grey-level thresholding -------
# Otsu picks the threshold that maximises between-class variance.
# Returns a float threshold value; we build the binary mask with NumPy.
thresh_val = threshold_otsu(nuclei)
binary = nuclei > thresh_val  # True where pixel > threshold (foreground)

# -- 3. Label connected components and count cells ----------------
# Each unique label ID corresponds to one nucleus (one cell).
labeled = label(binary)
n_cells = labeled.max()  # 0 = background, so max label = number of cells

# -- 4. Build the overlay ------------------------------------------
# Use the nuclear channel as a greyscale background and draw
# cell boundaries in red for visibility.
overlay = np.stack([nuclei] * 3, axis=-1)   # RGB copy of the nuclei image
borders = mark_boundaries(nuclei, labeled)  # 1-px-wide boundary mask
overlay[borders, 0] = 255                   # set red channel -> red outlines

# -- 5. Display the overlay ----------------------------------------
plt.figure(figsize=(8, 8))
plt.imshow(overlay, cmap='gray')
plt.title(f"Segmented nuclei – {n_cells} cells")
plt.axis("off")
plt.show()

# -- 6. Print results as a Markdown table -------------------------
print(f"| Input filename | Thresholding method | Thresholding value | Number of cells | Notes |")
print(f"|---|---|---|---|---|")
print(f"| {filename} | Otsu | {thresh_val:.2f} | {n_cells} | "
      f"Simple binary threshold on Hoechst channel; "
      f"no morphological cleanup or size filtering applied |")
