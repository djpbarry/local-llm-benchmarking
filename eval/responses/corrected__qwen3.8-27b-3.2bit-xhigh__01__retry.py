import numpy as np
from scipy import ndimage
from skimage.filters import threshold_otsu
import matplotlib.pyplot as plt
from IPython.display import Markdown, display

# Use only the nuclear channel (channel 0)
nuc = img[..., 0]

# Use a simple global grey-level threshold chosen by Otsu's method
thresh = float(threshold_otsu(nuc))

# Create a binary mask of nuclei: pixels above the threshold are nuclear
nuc_mask = nuc > thresh

# Count cells as connected components in the binary mask
# Use 8-connectivity so nuclei touching diagonally are treated as connected
structure = np.ones((3, 3), dtype=int)
_, n_cells = ndimage.label(nuc_mask, structure=structure)

# Build an RGB image for display:
# R = tubulin, G = actin, B = nuclei
rgb = np.stack([img[..., 1], img[..., 2], nuc], axis=-1).astype(np.float32)

# Rescale the image to 0-255 for display
rgb *= 255.0 / max(float(rgb.max()), 1.0)
rgb = np.clip(rgb, 0, 255).astype(np.uint8)

# Overlay the segmented nuclei in red on the RGB image
red = np.array([255, 0, 0], dtype=np.uint8)
overlay = np.where(nuc_mask[..., None], red, rgb).astype(np.uint8)

# Show the overlay
plt.figure(figsize=(10, 8))
plt.imshow(overlay)
plt.axis("off")
plt.title(f"Segmented cells: {n_cells}")
plt.show()

# Create and display a markdown summary table
table = f"""
| Input filename | Thresholding method | Thresholding value used | Number of cells | Notes |
|---|---|---|---|---|
| {filename} | Otsu global threshold | {thresh:.2f} | {n_cells} | Simple connected-component count; touching nuclei may merge into one object. |
"""
display(Markdown(table))
