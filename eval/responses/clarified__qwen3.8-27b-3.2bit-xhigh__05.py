# Use the existing filename variable; fall back to a placeholder if it is not defined
try:
    _ = filename
except NameError:
    filename = "image.tif"

# Imports for thresholding, labelling, plotting, and Markdown output
import numpy as np
import matplotlib.pyplot as plt
from skimage.filters import threshold_otsu
from skimage import measure
from IPython.display import display, Markdown

# Ensure img is a NumPy array
img = np.asarray(img)

# Extract the nuclear channel (channel 0).
# Prefer a channel-first layout (4, H, W); otherwise support (H, W, 4).
if img.ndim == 3 and img.shape[0] == 4:
    nuc = img[0]           # (channels, height, width)
elif img.ndim == 3 and img.shape[-1] == 4:
    nuc = img[..., 0]      # (height, width, channels)
else:
    nuc = img              # already a single 2D image

# Work in float for thresholding and display
nuc = nuc.astype(float)

# Simple global grey-level threshold: Otsu's method
threshold = threshold_otsu(nuc)
mask = nuc > threshold     # bright nuclear pixels become True

# Count cells: each connected component in the mask is one nucleus/cell
labels, n_cells = measure.label(mask, connectivity=8)

# Overlay segmented cells on the original nuclear channel
plt.figure(figsize=(8, 8))
plt.imshow(nuc, cmap="gray")
# Only draw labels if at least one cell was found
if n_cells > 0:
    plt.imshow(np.ma.masked_equal(labels, 0), alpha=0.5, cmap="viridis", interpolation="nearest")
plt.title(f"Segmented cells: {n_cells}")
plt.axis("off")
plt.show()

# Markdown table with the required columns
notes = ("Channel 0 (Hoechst) used; Otsu global grey-level threshold; "
         "connected components counted; no area filtering; overlay on nuclear channel.")
table = f"""| Input filename | Thresholding method used | Thresholding value used | Number of cells | Notes |
|---|---|---|---|---|
| {filename} | Otsu global grey-level threshold | {threshold:.2f} | {n_cells} | {notes} |
"""

# Display the table as Markdown in the notebook
display(Markdown(table))
