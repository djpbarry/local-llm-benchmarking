# Import required packages
import numpy as np
import matplotlib.pyplot as plt
from skimage.filters import threshold_otsu
from skimage.measure import label
from IPython.display import display, Markdown

# Extract the Hoechst/nuclear channel and convert to float for thresholding
nuc = img[..., 0].astype(float)

# Use a single global grey-level threshold selected by Otsu's method
thr = threshold_otsu(nuc)

# Create a binary mask: True where pixel intensity is above the threshold
mask = nuc > thr

# Count connected components in the mask.
# Each connected component is treated as one nucleus, i.e. one cell.
labels, n_cells = label(mask, connectivity=8)

# Make an RGB copy of the image for the overlay (ignore alpha channel)
rgb = img.astype(float)[..., :3]

# Normalise to [0, 1] so the overlay displays well for uint8/float images
max_val = rgb.max()
if max_val > 0:
    rgb = rgb / max_val

# Overlay: blend a green tint onto the detected nuclear regions
overlay = rgb.copy()
overlay[mask] = 0.5 * overlay[mask] + 0.5 * np.array([0.0, 1.0, 0.0])

# Show the overlay of the segmented cells on the original image
plt.figure(figsize=(10, 8))
plt.imshow(overlay)
plt.axis('off')
plt.title('Segmented cells (green)')
plt.show()

# Build the Markdown table summarising the analysis
md = f"""| Input filename | Thresholding method used | Thresholding value used | Number of cells | Notes |
|---|---|---|---|---|
| {filename} | Otsu global thresholding | {thr:.3f} | {n_cells} | Connected-component count on the Hoechst channel; assumes one nucleus per cell, and touching nuclei may be counted as one cell. |"""

# Render the Markdown table in the notebook output
display(Markdown(md))
