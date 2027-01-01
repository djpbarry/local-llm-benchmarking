# --- Imports (add at top of notebook if not already present) ---
import numpy as np
from skimage.filters import threshold_otsu   # Otsu grey-level thresholding
from skimage.measure import label             # connected-component labelling
from skimage.color import label2rgb           # colour overlay helper
import matplotlib.pyplot as plt
import pandas as pd

# --- Extract the nuclear channel (Hoechst) ---
# img is expected to be (H, W, 4); if shape is (4, H, W) swap the index
nuclei = img[:, :, 0] if img.ndim == 3 and img.shape[2] == 4 else img[0]

# --- Simple Otsu thresholding on the nuclear channel ---
threshold = threshold_otsu(nuclei)            # compute Otsu's optimal threshold
binary_mask = nuclei > threshold               # pixel > threshold → nucleus

# --- Count cells via connected-component labelling ---
labeled = label(binary_mask)                   # each distinct region gets an ID
num_cells = labeled.max()                      # max label ID == number of regions

# --- Build the colour overlay (segmentation on top of grayscale nuclei) ---
overlay = label2rgb(labeled, image=nuclei, alpha=0.4, bg_label=0)

# --- Display original nuclear channel alongside the overlay ---
fig, axes = plt.subplots(1, 2, figsize=(12, 5))
axes[0].imshow(nuclei, cmap='gray')
axes[0].set_title('Nuclei (Hoechst) – channel 0')
axes[1].imshow(overlay)
axes[1].set_title(f'Segmented overlay  (n = {num_cells})')
for ax in axes:
    ax.axis('off')                             # hide axis ticks for a cleaner look
plt.tight_layout()
plt.show()

# --- Markdown summary table ---
df = pd.DataFrame([{
    'Input filename':        filename,
    'Thresholding method':   "Otsu's method",
    'Thresholding value':    round(threshold, 2),
    'Number of cells':       num_cells,
    'Notes':                 'Threshold applied to Hoechst channel (ch 0). '
                              'Cell count = number of connected components.'
}])

# Rendering the DataFrame in Jupyter automatically produces a markdown table
df
