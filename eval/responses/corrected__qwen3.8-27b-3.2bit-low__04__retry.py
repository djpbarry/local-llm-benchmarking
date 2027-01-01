import numpy as np
import matplotlib.pyplot as plt
from skimage.filters import threshold_otsu
from skimage.measure import label
from skimage.segmentation import find_boundaries

# ------------------------------------------------------------------
# 1. Extract the nuclear (Hoechst) channel
# ------------------------------------------------------------------
nuc = img[..., 0]          # 2D array of shape (501, 667)

# ------------------------------------------------------------------
# 2. Simple grey-level thresholding (Otsu's method)
# ------------------------------------------------------------------
thresh = threshold_otsu(nuc)  # automatically picks optimal threshold
binary = nuc > thresh         # binary mask: True = nucleus, False = background

# ------------------------------------------------------------------
# 3. Count cells via connected-component labelling
# ------------------------------------------------------------------
labeled = label(binary)       # each unique label = one nucleus
n_cells = labeled.max()       # number of labelled regions (= number of cells)

# ------------------------------------------------------------------
# 4. Build an overlay: nuclear channel + red boundaries
# ------------------------------------------------------------------
boundaries = find_boundaries(labeled, mode='overlay')  # 1 at region edges
overlay = np.stack([nuc] * 3, axis=-1)                 # make RGB copy
overlay[boundaries] = [255, 0, 0]                      # paint boundaries red

plt.figure(figsize=(10, 8))
plt.imshow(overlay)
plt.title(f"Segmented nuclei – {n_cells} cells")
plt.axis('off')
plt.show()

# ------------------------------------------------------------------
# 5. Markdown summary table
# ------------------------------------------------------------------
print(f"""| Field | Value |
|-------|-------|
| Input filename | `{filename}` |
| Thresholding method | Otsu |
| Thresholding value | {thresh:.1f} |
| Number of cells | {n_cells} |
| Notes | Some nuclei are touching; connected-component counting will merge them, so the true count may be slightly higher. |""")
