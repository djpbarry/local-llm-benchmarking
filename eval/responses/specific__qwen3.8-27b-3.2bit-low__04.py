# Import necessary libraries
import numpy as np
import matplotlib.pyplot as plt
from skimage import morphology, measure
from skimage.filters import threshold_otsu
import pandas as pd

# Extract the nuclei channel (channel index 0 = Hoechst)
nuclei = img[0]

# Apply Otsu's method for simple grey-level thresholding
threshold_value = threshold_otsu(nuclei)
binary_mask = nuclei > threshold_value

# Remove small objects (e.g. noise) with a morphological opening
binary_mask = morphology.opening(binary_mask, morphology.disk(2))

# Label connected components and count cells
labels = measure.label(binary_mask)
num_cells = labels.max()  # max label value = number of connected regions

# Create an overlay: Hoechst channel with cell boundaries in red
fig, ax = plt.subplots(figsize=(8, 8))
ax.imshow(nuclei, cmap='gray')
# Draw boundaries by finding edges of the label image
boundary = labels > 0
boundary_edges = boundary ^ morphology.erosion(boundary)
ax.imshow(boundary_edges, cmap='autumn', alpha=0.7)
ax.set_title(f"Segmented Nuclei (n = {num_cells})")
ax.axis('off')
plt.tight_layout()
plt.show()

# Build and display the results table in markdown
df = pd.DataFrame([{
    "Input filename": filename,
    "Thresholding method": "Otsu's method",
    "Thresholding value": round(threshold_value, 2),
    "Number of cells": num_cells,
    "Notes": "2-pixel morphological opening applied to remove noise"
}])
print(df.to_markdown(index=False))
