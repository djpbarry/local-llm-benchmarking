# Cell counting script for 2D multichannel fluorescence microscopy
# Assumes `img` is already loaded with shape (4, H, W) corresponding to:
#   Channel 0: Nuclei (Hoechst)
#   Channel 1: Tubulin
#   Channel 2: Actin (Phalloidin)
#   Channel 3: YAP/TAZ

import numpy as np
from skimage.filters import threshold_otsu
from scipy import ndimage
import matplotlib.pyplot as plt

# ---------------------------------------------------------------
# 1. Extract the nuclear channel (index 0 = Hoechst)
# ---------------------------------------------------------------
nuclei = img[0]

# ---------------------------------------------------------------
# 2. Simple grey-level thresholding using Otsu's method
#    (automatically determines the optimal threshold value)
# ---------------------------------------------------------------
thresh_value = threshold_otsu(nuclei)          # compute Otsu threshold
binary = nuclei > thresh_value                  # convert to binary mask

# ---------------------------------------------------------------
# 3. Label connected components to count individual cells
# ---------------------------------------------------------------
labeled, num_cells = ndimage.label(binary)      # each unique label = one cell

# ---------------------------------------------------------------
# 4. Visualise: overlay of segmented cells on the nuclear channel
# ---------------------------------------------------------------
fig, axes = plt.subplots(1, 2, figsize=(12, 5))

# Left panel: raw nuclei channel
axes[0].imshow(nuclei, cmap='gray')
axes[0].set_title('Nuclei (Hoechst)')
axes[0].axis('off')

# Right panel: binary segmentation overlaid in red on the nuclei channel
axes[1].imshow(nuclei, cmap='gray')
axes[1].imshow(binary, cmap='Reds', alpha=0.45)
axes[1].set_title(f'Segmented Cells (n = {num_cells})')
axes[1].axis('off')

plt.tight_layout()
plt.show()

# ---------------------------------------------------------------
# 5. Output summary table in Markdown format
# ---------------------------------------------------------------
table = f"""
| Input Filename | Thresholding Method | Threshold Value | Number of Cells | Notes |
|----------------|--------------------|----------------|-----------------|-------|
| {filename}     | Otsu               | {thresh_value:.1f} | {num_cells}     | Binary mask from channel 0 (Hoechst); no morphological cleanup applied |
"""
print(table)
