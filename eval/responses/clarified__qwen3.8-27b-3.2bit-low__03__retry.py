# Import required libraries
import numpy as np
from scipy.ndimage import label
from skimage.filters import threshold_otsu
import matplotlib.pyplot as plt

# ------------------------------------------------------------------
# 1. EXTRACT THE NUCLEAR CHANNEL
#    img is expected to have shape (channels, rows, cols)
#    Channel 0 = Nuclei (Hoechst)
# ------------------------------------------------------------------
nuclear = img[0]

# ------------------------------------------------------------------
# 2. THRESHOLDING
#    Use Otsu's method to automatically determine the threshold
#    from the grey-level histogram of the nuclear channel
# ------------------------------------------------------------------
thresh = threshold_otsu(nuclear)          # Compute Otsu threshold value
binary = nuclear > thresh                 # Binarise: pixels above threshold = 1

# ------------------------------------------------------------------
# 3. COUNT CELLS
#    Label connected components in the binary image.
#    Each connected region is assumed to be one nucleus/cell.
# ------------------------------------------------------------------
labeled, num_cells = label(binary)        # num_cells = number of connected regions

# ------------------------------------------------------------------
# 4. OVERLAY SEGMENTATION ON THE NUCLEAR CHANNEL
#    Use a masked array so only labelled regions are coloured;
#    unlabelled pixels are transparent, revealing the grayscale
#    nuclear image underneath.
# ------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(8, 8))
ax.imshow(nuclear, cmap='gray')                            # Base: grayscale nuclei
overlay = np.ma.masked_where(labeled == 0, labeled)       # Mask background
ax.imshow(overlay, cmap='nipy_spectral', alpha=0.5)       # Coloured labels
ax.set_title(f'Segmented cells: {num_cells}')
plt.tight_layout()
plt.show()

# ------------------------------------------------------------------
# 5. MARKDOWN RESULTS TABLE
# ------------------------------------------------------------------
table = f"""
| Input filename | Thresholding method | Thresholding value | Number of cells | Notes |
|---|---|---|---|---|
| `{filename}` | Otsu | {thresh:.1f} | {num_cells} | Each connected component in the binarised Hoechst channel counted as one cell. |
"""
print(table)
