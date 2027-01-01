import numpy as np
import matplotlib.pyplot as plt
from scipy.ndimage import label          # connected-component labelling
from skimage.filters import threshold_otsu  # Otsu grey-level threshold

# ---------------------------------------------------------------------------
# 1. Extract the nuclear channel (index 0 = Hoechst)
#    img shape is assumed to be (C, H, W) with C = 4 channels.
# ---------------------------------------------------------------------------
nuclei = img[0]

# ---------------------------------------------------------------------------
# 2. Simple grey-level thresholding (Otsu's method)
#    Otsu picks the threshold that minimises intra-class variance,
#    giving a single scalar separating "foreground" (cells) from background.
# ---------------------------------------------------------------------------
thresh = threshold_otsu(nuclei)   # returns a single float threshold
binary = nuclei > thresh          # True where a nucleus is present

# ---------------------------------------------------------------------------
# 3. Count cells via connected-component labelling
#    Each labelled region corresponds to one cell.
# ---------------------------------------------------------------------------
labeled, n_cells = label(binary)  # n_cells = number of connected regions

# ---------------------------------------------------------------------------
# 4. Overlay: nuclear channel (greyscale) + coloured segmentation
# ---------------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(8, 8))
ax.imshow(nuclei, cmap='gray', vmin=0, vmax=nuclei.max())   # background
ax.imshow(labeled, cmap='Set1', alpha=0.4)                   # segmentation overlay
ax.set_title(f'Segmented cells: {n_cells}')
plt.tight_layout()
plt.show()

# ---------------------------------------------------------------------------
# 5. Markdown summary table
# ---------------------------------------------------------------------------
print(f"""
| Input Filename   | Thresholding Method | Thresholding Value | Number of Cells | Notes                                          |
|:-----------------|:--------------------|:------------------|:---------------:|:-----------------------------------------------|
| `{filename}`     | Otsu                | {thresh:.1f}       | {n_cells}        | Nuclear (Hoechst) channel; 4-connectivity      |
""")
