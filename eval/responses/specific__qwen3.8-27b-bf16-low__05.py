# Import necessary libraries
from skimage.filters import threshold_otsu
from skimage.measure import label, regionprops
from skimage.morphology import binary_closing
from matplotlib import pyplot as plt
import numpy as np
import pandas as pd
from IPython.display import display, Markdown

# --- Extract the nuclear channel (Hoechst, channel index 0) ---
# Handle both (C,H,W) and (H,W,C) array shapes
if img.shape[0] == 4:
    nuclei = img[0]       # Shape is (C, H, W) → take first channel
elif img.shape[-1] == 4:
    nuclei = img[..., 0]  # Shape is (H, W, C) → take first channel
else:
    nuclei = img          # Fallback: assume single channel

# --- Apply Otsu's method for automatic thresholding ---
# Otsu minimises intra-class variance; a robust default for bimodal distributions
thresh_value = threshold_otsu(nuclei)
binary_mask = nuclei > thresh_value

# --- Clean up the mask with a small morphological closing ---
# Fills tiny gaps between touching nuclei to improve separation later
binary_mask = binary_closing(binary_mask, footprint=np.ones((3, 3)))

# --- Label connected components and count cells ---
# Each connected region in the binary mask is assumed to be one nucleus
labeled = label(binary_mask)
num_cells = labeled.max()  # label 0 is background, so max label = cell count

# --- Create an overlay: original nuclear channel + labelled cell boundaries ---
fig, axes = plt.subplots(1, 2, figsize=(12, 5))

# Left: original nuclear channel
axes[0].imshow(nuclei, cmap='gray')
axes[0].set_title('Nuclear Channel (Hoechst)')
axes[0].axis('off')

# Right: overlay — show nuclear channel with coloured cell outlines
axes[1].imshow(nucleari if False else nuclei, cmap='gray', alpha=0.6)
# Draw boundaries of each labelled region in red
from skimage.segmentation import find_boundaries
boundaries = find_boundaries(labeled, mode='thin')
axes[1].imshow(boundaries, cmap='Reds', alpha=0.8)
axes[1].set_title(f'Segmented Cells (n = {num_cells})')
axes[1].axis('off')

plt.tight_layout()
plt.show()

# --- Build the summary table in Markdown format ---
table_data = {
    'Input Filename': [filename],
    'Thresholding Method': ['Otsu'],
    'Thresholding Value': [f'{thresh_value:.2f}'],
    'Number of Cells': [num_cells],
    'Notes': [f'Binary mask cleaned with 3×3 closing; '
              f'{num_cells} connected components detected']
}
df = pd.DataFrame(table_data)
display(Markdown(df.to_markdown(index=False)))
