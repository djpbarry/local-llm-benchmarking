# Assumes img and filename are already defined in the notebook.
import numpy as np
import matplotlib.pyplot as plt
from skimage import filters, measure
from IPython.display import display, Markdown

# Use only the nuclear channel for segmentation.
# Channel 0 is Hoechst nuclei.
nuclei = img[..., 0]

# Simple global grey-level thresholding.
# Otsu is in skimage.filters, not skimage.exposure.
threshold = filters.threshold_otsu(nuclei)

# Binary mask: True for pixels brighter than the threshold.
nuclear_mask = nuclei > threshold

# Count cells as connected foreground regions.
# connectivity=1 uses orthogonal pixel neighbours.
labels = measure.label(nuclear_mask, background=0, connectivity=1)
n_cells = len(np.unique(labels)) - 1

# Prepare an RGB image for display from the first three channels.
rgb = img[..., :3].astype(float)

# Normalise intensities to 0-1 for display.
rgb_max = rgb.max()
if rgb_max > 0:
    rgb = rgb / rgb_max

# Create overlay: keep original image and tint segmented nuclei green.
overlay = rgb.copy()
overlay[nuclear_mask] = 0.5 * overlay[nuclear_mask] + 0.5 * np.array([0.0, 1.0, 0.0])

# Show overlay of segmented cells.
plt.figure(figsize=(10, 8))
plt.imshow(overlay)
plt.title(f"Segmented cells: {n_cells}")
plt.axis("off")
plt.show()

# Build markdown summary table.
threshold_value = int(round(threshold))
notes = (
    "Otsu global thresholding on nuclear channel. "
    "Cells counted as connected components. "
    "Touching nuclei may merge and be undercounted. "
    "Overlay displays the first three image channels as RGB."
)

markdown_table = f"""
| Input filename | Thresholding method used | Thresholding value used | Number of cells | Notes |
|---|---|---|---|---|
| {filename} | Otsu global thresholding | {threshold_value} | {n_cells} | {notes} |
"""

# Display the markdown table.
display(Markdown(markdown_table))
