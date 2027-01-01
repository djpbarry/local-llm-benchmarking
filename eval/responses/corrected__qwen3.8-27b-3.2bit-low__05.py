import numpy as np
from scipy.ndimage import label
from skimage.filters import threshold_otsu
import matplotlib.pyplot as plt

# ------------------------------------------------------------------
# 1. SEGMENTATION
# ------------------------------------------------------------------

# Extract the nuclear (Hoechst) channel – index 0 along the last axis
nuclear = img[..., 0]

# Compute an automatic threshold using Otsu's method.
# This finds the value that best separates foreground (nuclei) from background.
thresh = threshold_otsu(nuclear)

# Build a binary mask: True where the pixel intensity exceeds the threshold
mask = nuclear > thresh

# Label each connected component in the binary mask.
# Each distinct labelled region is counted as one cell.
# Note: touching nuclei will be merged into a single component,
# so the count may be an underestimate.
labeled, num_cells = label(mask)

# ------------------------------------------------------------------
# 2. OVERLAY VISUALISATION
# ------------------------------------------------------------------

# Build a 3-channel overlay image for display.
# Start with the nuclear channel rendered as a grey image.
grey = (nuclear / nuclear.max() * 255).astype(np.uint8)
overlay = np.stack([grey, grey, grey], axis=-1)  # RGB copy of grey

# Paint the segmented nuclei in solid red so they stand out clearly.
overlay[mask, 0] = 255  # R channel
overlay[mask, 1] = 0    # G channel
overlay[mask, 2] = 0    # B channel

# Display the overlay
fig, ax = plt.subplots(figsize=(10, 8))
ax.imshow(overlay)
ax.set_title(f"Cell count: {num_cells}")
ax.axis("off")
plt.tight_layout()
plt.show()

# ------------------------------------------------------------------
# 3. MARKDOWN SUMMARY TABLE
# ------------------------------------------------------------------

method = "Otsu's method"
notes = "Touching nuclei are merged; count is likely an underestimate."

table = f"""
| Input filename | Thresholding method | Thresholding value | Number of cells | Notes |
|---|---|---|---|---|
| {filename} | {method} | {thresh:.1f} | {num_cells} | {notes} |
"""

print(table)
