# Import packages needed for thresholding, labelling and plotting
import numpy as np
import matplotlib.pyplot as plt
from skimage import filters, measure, morphology

# ---------------------------------------------------------------
# 1. Segment the nuclear channel with a simple global threshold
# ---------------------------------------------------------------

# The nuclear channel is the first channel in the last axis
nuclei = img[..., 0]

# Otsu thresholding: automatically chooses a grey-level threshold
threshold = filters.threshold_otsu(nuclei)

# Binary mask: True where pixels are brighter than the threshold
mask = nuclei > threshold

# Mild erosion helps to break thin connections between touching nuclei.
# This is a simple post-processing step, not a new threshold.
mask = morphology.binary_erosion(mask, morphology.disk(1))

# ---------------------------------------------------------------
# 2. Count cells as connected components in the binary mask
# ---------------------------------------------------------------

# Label each connected foreground region and count the regions
labels, n_cells = measure.label(mask, return_num=True)
n_cells = int(n_cells)

# ---------------------------------------------------------------
# 3. Overlay the segmentation on the original image
# ---------------------------------------------------------------

fig, ax = plt.subplots(figsize=(10, 8))

# Display the original image using its first three channels as RGB
ax.imshow(img[..., :3])

# Overlay the labelled nuclei; background label 0 is hidden
ax.imshow(np.ma.masked_where(labels == 0, labels),
          cmap="nipy_spectral", alpha=0.35)

ax.set_title(f"Segmented cells: {n_cells}")
plt.show()

# ---------------------------------------------------------------
# 4. Print a markdown table summarising the analysis
# ---------------------------------------------------------------

notes = ("Otsu threshold on Hoechst channel; mild binary erosion used to reduce "
         "merging of touching nuclei. Count is approximate if nuclei are very dim, "
         "very small, or densely packed.")

print(f"""
| Input filename | Thresholding method used | Thresholding value used | Number of cells | Notes |
|---|---|---|---|---|
| {filename} | Otsu global grey-level threshold | {threshold:.1f} | {n_cells} | {notes} |
""")
