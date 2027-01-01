# ============================================================
# Cell counting from multichannel fluorescence microscopy image
# ============================================================
# Assumptions:
#   - img is a 3D array with shape (num_channels, height, width)
#   - Channel 0 = Nuclei (Hoechst)
#   - Channel 1 = Tubulin
#   - Channel 2 = Actin (Phalloidin)
#   - Channel 3 = YAP/TAZ
# ============================================================

import numpy as np
from skimage.filters import threshold_otsu
from skimage.measure import label
from scipy.ndimage import binary_fill_holes
import matplotlib.pyplot as plt
import pandas as pd

# --- Extract the nuclear channel (index 0) ---
nuclear = img[0]

# --- Apply Otsu's method to find an optimal threshold ---
# This automatically separates foreground (nuclei) from background
thresh = threshold_otsu(nuclear)

# --- Create a binary mask: pixels above threshold are foreground ---
binary = nuclear > thresh

# --- Fill any holes within the binary mask ---
# Nuclei should be solid regions; hole-filling prevents undercounting
binary = binary_fill_holes(binary)

# --- Label connected components ---
# Each unique label corresponds to one cell
labeled = label(binary)

# --- Count cells (the max label value equals the number of regions) ---
num_cells = labeled.max()

# --- Visualise: overlay segmentation on the nuclear channel ---
fig, axes = plt.subplots(1, 2, figsize=(12, 5))

axes[0].imshow(nuclear, cmap='gray')
axes[0].set_title('Nuclear channel (Hoechst)')
axes[0].axis('off')

axes[1].imshow(nuclear, cmap='gray')
axes[1].imshow(labeled, cmap='nipy_spectral', alpha=0.4)  # colour overlay
axes[1].set_title(f'Segmented cells: {num_cells}')
axes[1].axis('off')

plt.tight_layout()
plt.show()

# --- Build the results table ---
df = pd.DataFrame([{
    'Input filename': filename,
    'Thresholding method': "Otsu's method",
    'Thresholding value': round(thresh, 2),
    'Number of cells': num_cells,
    'Notes': 'Hole-filled binary mask; connected components counted.'
}])

# Print as a markdown table
print(df.to_markdown(index=False))
