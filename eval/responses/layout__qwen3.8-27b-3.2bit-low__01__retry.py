# Import required libraries
import numpy as np
from scipy import ndimage
from skimage.measure import threshold_otsu
import matplotlib.pyplot as plt

# ------------------------------------------------------------------
# Step 1: Extract the nuclear (Hoechst) channel
# The channels are stored along the last axis, in order:
#   0 = Nuclei, 1 = Tubulin, 2 = Actin, 3 = YAP/TAZ
# ------------------------------------------------------------------
nuclear = img[:, :, 0]

# ------------------------------------------------------------------
# Step 2: Apply Otsu's grey-level threshold to separate nuclei
# from background. Otsu's method finds the threshold that minimises
# the intra-class variance of the two resulting pixel classes.
# ------------------------------------------------------------------
threshold = threshold_otsu(nuclear)
binary = nuclear > threshold  # True where pixel belongs to a nucleus

# ------------------------------------------------------------------
# Step 3: Label connected components in the binary mask.
# Each connected component corresponds to one cell nucleus.
# ------------------------------------------------------------------
labeled, num_cells = ndimage.label(binary)

# ------------------------------------------------------------------
# Step 4: Create an overlay of the segmentation on the nuclear image
# We display the grayscale nuclear channel and overlay the labeled
# segments with a semi-transparent colour map so boundaries are visible.
# ------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(10, 8))
ax.imshow(nuclear, cmap='gray', label='Hoechst')
ax.imshow(labeled, cmap='nipy_spectral', alpha=0.4, label='Segmented cells')
ax.set_title(f'Cell segmentation – {num_cells} cells detected')
ax.legend(loc='upper right')
plt.show()

# ------------------------------------------------------------------
# Step 5: Print results as a markdown table (renders nicely in Jupyter)
# ------------------------------------------------------------------
print(f"""
| Input filename | Thresholding method | Threshold value | Number of cells | Notes |
|:---|:---|:---|:---|:---|
| {filename} | Otsu | {threshold:.2f} | {num_cells} | Grey-level threshold applied to Hoechst channel; connected components used as cell count. No morphological cleaning or size filtering applied. |
""")
