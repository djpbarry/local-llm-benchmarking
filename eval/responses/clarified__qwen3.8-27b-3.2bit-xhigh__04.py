import numpy as np
import matplotlib.pyplot as plt
from scipy.ndimage import label
from skimage.filters import threshold_otsu
from skimage.color import label2rgb
from IPython.display import display, Markdown

# Use the existing filename variable if present; otherwise use a safe default.
filename = str(globals().get("filename", "unknown"))

# Extract the nuclei channel (channel 0).
# This handles common image layouts: (H, W), (C, H, W), or (H, W, C).
arr = np.asarray(np.squeeze(img))

if arr.ndim == 2:
    nuclei = arr                       # already a single 2D channel
elif arr.ndim == 3:
    # If the last dimension looks like channels, use channel-last layout.
    # Otherwise, assume channel-first layout.
    nuclei = arr[..., 0] if arr.shape[-1] in (3, 4) else arr[0]
else:
    # Fallback for unusual layouts: treat first axis as channels.
    nuclei = arr[0]

# Simple grey-level thresholding using Otsu's method.
threshold = float(threshold_otsu(nuclei))

# Binary mask: pixels above threshold are considered nucleus.
mask = nuclei > threshold

# Count cells as connected components in the binary nuclear mask.
labels, n_cells = label(mask)

# Create a simple overlay: nuclear channel plus coloured segmentation labels.
# Only the nuclear channel is shown because it is the channel used for segmentation.
if n_cells > 0:
    overlay = label2rgb(labels, image=nuclei, alpha=0.35, bg_label=0)
else:
    overlay = nuclei

# Display the overlay image.
plt.figure(figsize=(6, 6))
plt.imshow(overlay, cmap="gray")       # cmap is ignored if overlay is RGB
plt.title(f"{filename}: {n_cells} cells")
plt.axis("off")
plt.show()

# Markdown result table.
method = "Otsu grey-level thresholding"
notes = (
    "Each connected component in the nuclear channel is counted as one cell. "
    "Touching nuclei may be undercounted."
    if n_cells > 0
    else "No cells detected; check image, channel order, and threshold."
)

table = f"""
| Input filename | Thresholding method used | Thresholding value used | Number of cells | Notes |
|---|---|---|---|---|
| {filename} | {method} | {threshold:.2f} | {n_cells} | {notes} |
"""

# Render the table as Markdown in the notebook.
display(Markdown(table))
