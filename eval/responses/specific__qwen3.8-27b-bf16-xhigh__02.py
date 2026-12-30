# Imports
import numpy as np
import matplotlib.pyplot as plt
from scipy import ndimage
from skimage.filters import threshold_otsu
from skimage.morphology import remove_small_objects
from skimage.measure import find_contours

# Make sure a filename variable exists for the markdown table
if 'filename' not in globals():
    filename = 'input_image.tif'

# Convert to numeric array and remove any size-1 axes from the TIF
img = np.squeeze(np.asarray(img, dtype=np.float32))

# Standardise shape to (channels, rows, cols)
if img.ndim == 2:
    img = img[None, :, :]                 # single-channel fallback
elif img.ndim == 3 and img.shape[-1] in (3, 4):
    img = img.transpose(2, 0, 1)          # move channel axis to first position

# Channel 0 is assumed to be Hoechst/nuclei
nuclei = img[0]

# Simple global grey-level thresholding using Otsu's method
method = "Otsu global grey-level threshold"
try:
    thr = float(threshold_otsu(nuclei))
except Exception:
    thr = float(np.median(nuclei))        # fallback for flat images
mask = nuclei > thr

# Remove very small specks that are unlikely to be nuclei
min_size = 20
mask = remove_small_objects(mask, min_size=min_size)

# Label connected foreground regions; each region is counted as one cell
labels, n_cells = ndimage.label(mask)

# Helper to scale a channel to 0-1 for display
def norm(x):
    x = np.asarray(x, dtype=np.float32)
    return np.clip((x - x.min()) / (x.max() - x.min() + 1e-12), 0, 1)

# Build an RGB composite: nuclei=blue, actin=red, YAP/TAZ=green
rgb = np.zeros((*nuclei.shape, 3), dtype=np.float32)
rgb[..., 2] = norm(nuclei)

# Add actin and YAP/TAZ channels if present
if img.shape[0] > 2:
    rgb[..., 0] = norm(img[2])            # actin -> red
if img.shape[0] > 3:
    rgb[..., 1] = norm(img[3])            # YAP/TAZ -> green

# Overlay segmented cell boundaries on the image
plt.figure(figsize=(10, 10))
plt.imshow(rgb)

# Draw each segmented nucleus as a green contour
for contour in find_contours(mask, level=0.5):
    plt.plot(contour[:, 1], contour[:, 0], color="lime", linewidth=1)

plt.title(f"Segmented cells: {n_cells}")
plt.axis("off")
plt.show()

# Create a markdown table with the requested columns
notes = (
    f"Channel 0 used as nuclei; shape {img.shape}; "
    f"removed blobs < {min_size} px; assuming one nucleus per cell."
)

table = f"""
| Input filename | Thresholding method used | Thresholding value used | Number of cells | Notes |
|---|---|---:|---:|---|
| {filename} | {method} | {thr:.4g} | {n_cells} | {notes} |
"""

# Print the table in markdown format
print(table)
