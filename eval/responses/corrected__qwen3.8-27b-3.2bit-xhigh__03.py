# Import packages for thresholding, labelling, plotting, and markdown output
import matplotlib.pyplot as plt
from skimage import filters, measure
from IPython.display import display, Markdown

# Use only the Hoechst/nuclei channel for cell counting
nuclei = img[..., 0]

# Simple grey-level thresholding: Otsu automatically separates
# bright nuclei from the dark background
threshold = filters.threshold_otsu(nuclei)

# Binary mask of thresholded nuclear pixels
mask = nuclei >= threshold

# Count cells as connected components in the thresholded mask
# connectivity=2: 8-neighbour connectivity for 2D images
labels, n_cells = measure.label(mask, return_num=True, connectivity=2)

# Overlay the labelled cells on the original image.
# Display the first three fluorescence channels as an RGB composite.
fig, ax = plt.subplots(figsize=(10, 8))
ax.imshow(img[..., :3])
ax.imshow(labels, cmap='nipy_spectral', alpha=0.35)
ax.set_title(f'Segmented nuclei: {n_cells}')
plt.show()

# Markdown table with required columns
table = f"""
| Input filename | Thresholding method used | Thresholding value used | Number of cells | Notes |
|---|---|---|---|---|
| {filename} | Otsu | {threshold:.1f} | {n_cells} | Global Otsu threshold on Hoechst; connected components; touching nuclei may be merged; display uses channels 0-2. |
"""

# Render the table in the Jupyter notebook
display(Markdown(table))
