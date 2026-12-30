# =====================================================================
# Imports
# =====================================================================
import numpy as np
import matplotlib.pyplot as plt
from skimage.filters import threshold_otsu
from skimage.measure import label
from IPython.display import Markdown, display

# Use the filename variable if it already exists in the notebook.
# If not, use a placeholder so the cell still runs.
try:
    filename
except NameError:
    filename = "unknown.tif"

# =====================================================================
# 1. Extract the nuclear channel
# =====================================================================
# Channel order is assumed to be:
#   0 = Nuclei (Hoechst)
#   1 = Tubulin
#   2 = Actin
#   3 = YAP/TAZ
#
# We support two common layouts:
#   img.shape == (channels, height, width)   # most common for TIF stacks
#   img.shape == (height, width, channels)
#
# If img is already 2D, assume it is the nuclear channel.

if img.ndim == 2:
    # Single 2D image: use it directly as the nuclear channel.
    nuc = img

elif img.shape[-1] == 4 and img.shape[0] != 4:
    # Channel-last layout: (height, width, 4)
    nuc = img[..., 0]

else:
    # Default to channel-first layout: (4, height, width)
    nuc = img[0]

# =====================================================================
# 2. Simple grey-level thresholding: Otsu's method
# =====================================================================
# Otsu's method is a simple automatic global thresholding method.
# It chooses a threshold that best separates dark and bright pixels.

if nuc.max() - nuc.min() > 0:
    threshold_method = "Otsu's global grey-level thresholding"
    threshold_value = float(threshold_otsu(nuc))

    # Pixels above the threshold are considered nuclei.
    mask = nuc > threshold_value

else:
    # If the image is constant/empty, avoid thresholding errors.
    threshold_method = "Otsu's global grey-level thresholding (skipped: constant image)"
    threshold_value = 0.0
    mask = np.zeros(nuc.shape, dtype=bool)

# =====================================================================
# 3. Count cells
# =====================================================================
# Label connected regions in the binary mask.
# Each labelled region is counted as one nucleus, and therefore one cell.
labels = label(mask)

# If no nuclei are present, labels.max() is 0.
n_cells = labels.max()

# =====================================================================
# 4. Overlay segmented cells on the original image
# =====================================================================
# Helper function to rescale a channel to [0, 1] for display.
def norm(a):
    return (a - a.min()) / (a.max() - a.min() + 1e-12)

# Make a displayable RGB image.
# Pseudo-colour convention:
#   Red   = Tubulin
#   Green = Actin
#   Blue  = Nuclei
#
# YAP/TAZ is not shown in this RGB overlay, but the nuclei overlay is
# what matters for the cell-counting result.

if img.ndim == 3 and img.shape[-1] == 4 and img.shape[0] != 4:
    # Channel-last: (height, width, 4)
    rgb = np.dstack([
        norm(img[..., 1]),   # Tubulin -> red
        norm(img[..., 2]),   # Actin   -> green
        norm(img[..., 0])    # Nuclei  -> blue
    ])

elif img.ndim == 3:
    # Channel-first: (4, height, width)
    rgb = np.dstack([
        norm(img[1]),        # Tubulin -> red
        norm(img[2]),        # Actin   -> green
        norm(img[0])         # Nuclei  -> blue
    ])

else:
    # If only one channel is available, show it as grayscale.
    rgb = np.dstack([norm(nuc)] * 3)

# Overlay the segmented nuclei in red.
overlay = rgb.copy()
overlay[mask] = 0.4 * overlay[mask] + 0.6 * np.array([1.0, 0.0, 0.0])

# Display the overlay.
plt.figure(figsize=(8, 8))
plt.imshow(overlay)
plt.title("Segmented nuclei (red) overlaid on original image")
plt.axis("off")
plt.tight_layout()
plt.show()

# =====================================================================
# 5. Markdown output table
# =====================================================================
# Prevent pipe characters in the filename from breaking the Markdown table.
safe_filename = str(filename).replace("|", "/")

notes = (
    "Used channel 0 = Hoechst nuclei. "
    "Otsu global threshold. "
    "Cells = labelled connected components. "
    "No area or shape filtering applied. "
    "Touching nuclei may be counted as one cell."
)

table = f"""
| Input filename | Thresholding method used | Thresholding value used | Number of cells | Notes |
|---|---|---|---|---|
| {safe_filename} | {threshold_method} | {threshold_value:.3f} | {n_cells} | {notes} |
"""

# Render the table as Markdown in the notebook.
display(Markdown(table))
