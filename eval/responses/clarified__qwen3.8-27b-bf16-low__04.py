# Import necessary libraries
from skimage.filters import threshold_otsu
from skimage.measure import label, find_contours
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# Define input filename (update this to match your file)
filename = "sample.tif"

# Extract the nuclear channel (channel index 0 = Hoechst)
# Assumes img has shape (C, H, W) where C=4
nuclear = img[0]

# --- Simple grey-level thresholding (Otsu's method) ---
# Otsu automatically finds the optimal threshold that minimises intra-class variance
thresh = threshold_otsu(nuclear)

# Binarise: pixels above threshold are foreground (nuclei)
binary = nuclear > thresh

# --- Count cells using connected component labelling ---
# Each unique label corresponds to one segmented cell
labelled = label(binary)
n_cells = labelled.max()  # max label value = number of connected components

# --- Create overlay: composite RGB image with nuclear contours ---
# Build a 3-channel RGB composite from channels 1, 2, 3 (Tubulin, Actin, YAP/TAZ)
# Normalise each channel to [0, 1] for display
rgb = np.zeros((*img.shape[1:], 3), dtype=np.float32)
for i in range(3):
    ch = img[i + 1]  # skip channel 0 (nuclear)
    ch_norm = (ch - ch.min()) / (ch.max() - ch.min() + 1e-8)
    rgb[:, :, i] = ch_norm

# Find contours of the segmented nuclei and draw them on the overlay
contours = find_contours(binary, 0.5)  # 0.5 = mid-level of binary image
fig, ax = plt.subplots(figsize=(8, 8))
ax.imshow(rgb)
for c in contours:
    ax.plot(c[:, 1], c[:, 0], 'cyan', linewidth=1.5)  # draw contours in cyan
ax.set_title(f"Cell count: {n_cells}")
ax.axis('off')
plt.tight_layout()
plt.show()

# --- Markdown table with results ---
results = pd.DataFrame([{
    "Input filename": filename,
    "Thresholding method": "Otsu's method (skimage.filters.threshold_otsu)",
    "Thresholding value": round(float(thresh), 2),
    "Number of cells": n_cells,
    "Notes": f"Nuclear channel shape: {nuclear.shape}; binary foreground pixels: {binary.sum()}"
}])

# Display the table in the notebook
results.to_markdown(index=False)
