# Assumes `img` is already loaded and `filename` is already defined.
# Channel order: 0 = Hoechst, 1 = Tubulin, 2 = Actin, 3 = YAP/TAZ

import numpy as np
import matplotlib.pyplot as plt
from scipy import ndimage
from skimage.filters import threshold_otsu
from IPython.display import Markdown, display

# Work on a local array so we do not overwrite the original `img` variable
img_arr = np.asarray(img)

# If the image is stored as (Y, X, C), move channels to the first axis
if img_arr.ndim == 3 and img_arr.shape[-1] == 4 and img_arr.shape[0] != 4:
    img_arr = np.moveaxis(img_arr, -1, 0)

# Safety check: expect a 4-channel 2D array
if img_arr.ndim != 3 or img_arr.shape[0] != 4:
    raise ValueError("Expected a 4-channel 2D image.")

# Extract channels
nuclei = img_arr[0]    # Hoechst: used for segmentation
tubulin = img_arr[1]   # used for overlay
actin = img_arr[2]     # used for overlay

# Simple grey-level threshold: Otsu
if nuclei.max() > nuclei.min():
    threshold = float(threshold_otsu(nuclei))
else:
    threshold = float(nuclei.max())

# Binary mask: pixels above the threshold are considered nucleus
mask = nuclei > threshold

# Label connected components and remove tiny noise blobs
labels, n_objects = ndimage.label(mask)
min_area = 25  # minimum nucleus size in pixels; set to 1 for no filtering
if n_objects > 0:
    sizes = np.bincount(labels.ravel())[1:]
    keep = sizes >= min_area
    n_cells = int(keep.sum())
    mask = np.isin(labels, np.where(keep)[0] + 1)
else:
    n_cells = 0
    mask = np.zeros_like(mask, dtype=bool)

# Normalise a channel to the range 0-1 for display
def norm(a):
    a = a.astype(float)
    denom = a.max() - a.min()
    if denom == 0:
        return np.zeros_like(a)
    return (a - a.min()) / denom

# Simple RGB composite for the overlay (YAP/TAZ is not shown)
rgb = np.stack([norm(actin), norm(tubulin), norm(nuclei)], axis=-1)

# Overlay segmented cell boundaries on the composite image
fig, ax = plt.subplots(figsize=(8, 8))
ax.imshow(rgb)
ax.contour(mask, colors="lime")
ax.set_title(f"Cell overlay: {n_cells} cells")
plt.show()

# Use the existing filename variable if it is defined
try:
    filename
except NameError:
    filename = "input.tif"

# Additional useful information
notes = (
    f"Otsu on Hoechst; removed objects < {min_area} px; "
    f"touching nuclei not separated."
)

# Build and display a Markdown table
table = f"""
| Input filename | Thresholding method used | Thresholding value used | Number of cells | Notes |
|---|---|---|---|---|
| {filename} | Otsu | {threshold:.6g} | {n_cells} | {notes} |
"""
display(Markdown(table))
