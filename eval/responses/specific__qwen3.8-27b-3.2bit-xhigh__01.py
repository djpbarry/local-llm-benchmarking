# Import required packages
import numpy as np
import matplotlib.pyplot as plt
from skimage.filters import threshold_otsu
from skimage.measure import label
from IPython.display import Markdown, display

# Ensure the image is a NumPy array
img = np.asarray(img)

# Extract the Hoechst/nuclear channel.
# Handles both common layouts:
#   (4, H, W)  -> channel-first
#   (H, W, 4)  -> channel-last
if img.ndim == 2:
    nuclei = img
elif img.ndim == 3 and img.shape[0] == 4:
    nuclei = img[0]          # channel-first: 4 channels, H, W
elif img.ndim == 3 and img.shape[-1] == 4:
    nuclei = img[..., 0]     # channel-last: H, W, 4 channels
else:
    raise ValueError("Could not identify a 4-channel image.")

# Simple grey-level thresholding using Otsu's method
threshold = threshold_otsu(nuclei)

# Create a binary mask: pixels brighter than the threshold are nuclei
mask = nuclei > threshold

# Count cells as connected components in the binary mask
# connectivity=2 means 8-connected neighbours in 2D
cell_labels = label(mask, connectivity=2)
n_cells = int(cell_labels.max())

# Overlay: show the nuclear channel with red contours of the segmented cells
fig, ax = plt.subplots(figsize=(8, 8))
ax.imshow(nuclei, cmap="gray")
ax.contour(mask.astype(float), levels=[0.5], colors="red")
ax.set_title(f"Segmented nuclei: {n_cells} cells")
ax.axis("off")
plt.show()

# Notes for the Markdown table
note = (
    "No nuclei detected by thresholding."
    if n_cells == 0
    else (
        "Otsu threshold applied to the Hoechst channel; "
        "connected components counted as cells; "
        "assumes one nucleus per cell; no cleanup applied."
    )
)

# Build the Markdown table
method = "Otsu"
value = f"{float(threshold):.3g}"

table = f"""
| Input filename | Thresholding method | Thresholding value | Number of cells | Notes |
|---|---|---|---|---|
| {filename} | {method} | {value} | {n_cells} | {note} |
"""

# Display the table in Jupyter
display(Markdown(table))
