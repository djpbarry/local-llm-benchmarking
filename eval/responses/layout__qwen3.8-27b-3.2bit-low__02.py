import numpy as np
from scipy.ndimage import label
from skimage.filters import threshold_otsu
import matplotlib.pyplot as plt

# Filename (update to match your file)
filename = "image.tif"

# Extract the nuclear channel (Hoechst = index 0 along last axis)
nuclei = img[:, :, 0]

# Apply Otsu's method for automatic grey-level thresholding
threshold = threshold_otsu(nuclei)
binary = nuclei > threshold

# Count connected components; each component is one cell nucleus
labeled, n_cells = label(binary)

# Display overlay: original image with segmented nuclei highlighted in red
fig, ax = plt.subplots(figsize=(8, 6))
ax.imshow(img, cmap='gray')
ax.imshow(binary, cmap='Reds', alpha=0.5)
ax.set_title(f'Segmented nuclei ({n_cells} cells)')
plt.show()

# Output results as a markdown table
print(f"""
| Column | Value |
|--------|-------|
| Input filename | {filename} |
| Thresholding method | Otsu |
| Thresholding value | {threshold:.1f} |
| Number of cells | {n_cells} |
| Notes | Simple grey-level thresholding on Hoechst (nuclear) channel; connected components counted via scipy.ndimage.label |
""")
