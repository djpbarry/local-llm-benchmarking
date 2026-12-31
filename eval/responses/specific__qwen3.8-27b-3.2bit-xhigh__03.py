# Required imports
import numpy as np
import matplotlib.pyplot as plt
from skimage import measure, morphology, filters
from IPython.display import Markdown, display

# Make sure img is a NumPy array
img = np.asarray(img)

# Use the notebook's existing `filename` variable if present
filename = globals().get("filename", "image.tif")

# If the channels are stored last, e.g. (Y, X, 4), move them to the first axis
# so that img[0] is the first channel (Hoechst/nuclei)
if img.ndim in (3, 4) and img.shape[-1] == 4 and img.shape[0] != 4:
    img = np.moveaxis(img, -1, 0)

# Channel 0 is the nuclear/Hoechst channel
nuclei = img[0]

# Simple grey-level thresholding using Otsu's method
threshold = filters.threshold_otsu(nuclei)

# Binary mask: pixel is considered nucleus if intensity > threshold
mask = nuclei > threshold

# Remove very small objects before counting
# (change min_size if needed for your image scale)
mask = morphology.remove_small_objects(mask, min_size=50)

# Label each connected nucleus
labels = measure.label(mask, connectivity=2)

# The maximum label number equals the number of labelled objects
n_cells = int(labels.max())

# Make an RGB image from channels 0, 1, 2 for display
# (nuclei, tubulin, actin)
rgb = np.stack([img[0], img[1], img[2]], axis=-1).astype(float)

# Scale each channel to 0-1 so the display is not washed out
for c in range(3):
    m = rgb[..., c].max()
    if m > 0:
        rgb[..., c] /= m

# Overlay: show the RGB image and red contours around segmented nuclei
fig, ax = plt.subplots(figsize=(8, 8))
ax.imshow(rgb)
ax.contour(labels, levels=[0.5], colors="red", linewidths=1.5)
ax.set_title(f"Cell count: {n_cells}")
ax.axis("off")
plt.show()

# Notes for the markdown table
notes = (
    "Channel 0 (Hoechst) used; Otsu threshold; "
    "objects < 50 px removed; RGB display shows channels 0-2; "
    "touching nuclei are counted as one."
)

# Markdown table with the requested columns
table = f"""
| Input filename | Thresholding method | Thresholding value | Number of cells | Notes |
|---|---|---|---|---|
| {filename} | Otsu | {threshold:.3f} | {n_cells} | {notes} |
"""

# Render the table in the notebook
display(Markdown(table))
