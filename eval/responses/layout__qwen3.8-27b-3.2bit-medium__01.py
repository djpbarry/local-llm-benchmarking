# Import required libraries
import numpy as np
import matplotlib.pyplot as plt
from skimage import measure
from skimage.filters import threshold_otsu

# --- 1. Extract the nuclear (Hoechst) channel ---
# img shape is (501, 667, 4); channel 0 is nuclei
nuclear = img[:, :, 0]

# --- 2. Apply Otsu's grey-level thresholding to segment nuclei ---
# Otsu automatically picks a threshold that maximises inter-class variance
threshold_value = threshold_otsu(nuclear)
nuclear_binary = nuclear > threshold_value

# --- 3. Label connected components (each blob = one cell) ---
labeled = measure.label(nuclear_binary)
n_cells = labeled.max()  # label 0 is background, so max label = count

# --- 4. Create an overlay of the segmentation on the original image ---
# Show the RGB (channels 1-3) and overlay the nuclear mask in red
rgb = img[:, :, 1:]  # skip the nuclear channel, use the 3 colour channels
fig, ax = plt.subplots(figsize=(10, 8))
ax.imshow(rgb)
ax.imshow(labeled, cmap='nipy_spectral', alpha=0.4)  # colour-coded segments
ax.set_title(f"Cell segmentation overlay ({n_cells} cells)")
plt.tight_layout()
plt.show()

# --- 5. Build and print the markdown results table ---
# (Assumes `filename` and `img` are already defined in the notebook)
threshold_method = "Otsu"
notes = "Nuclear channel (Hoechst) used for segmentation."

table = f"""
| Input filename | Thresholding method | Thresholding value | Number of cells | Notes |
|---|---|---|---|---|
| `{filename}` | {threshold_method} | {threshold_value:.2f} | {n_cells} | {notes} |
"""
print(table)
