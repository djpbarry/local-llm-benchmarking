# This cell assumes:
# - `img` is already loaded as a NumPy array
# - `filename` is already defined
# - channel order is: 0=nuclei, 1=tubulin, 2=actin, 3=YAP/TAZ

import numpy as np
from scipy.ndimage import label
from scipy.ndimage.measurements import threshold_otsu
import matplotlib.pyplot as plt
from IPython.display import display, Markdown

# Convert to NumPy and remove singleton dimensions, e.g. Z=1 or T=1.
img = np.squeeze(np.asarray(img))

# Extract the nuclear channel and make a displayable RGB image.
# Works for shapes (height, width, 4) or (4, height, width).
# Display colours chosen as: actin = red, tubulin = green, nuclei = blue.
if img.ndim == 3 and img.shape[-1] == 4:
    nuclei = img[..., 0]              # Hoechst/nuclear channel
    rgb = img[..., [2, 1, 0]]         # actin, tubulin, nuclei -> R, G, B
elif img.ndim == 3 and img.shape[0] == 4:
    nuclei = img[0]                   # Hoechst/nuclear channel
    rgb = np.moveaxis(img[[2, 1, 0]], 0, -1)  # actin, tubulin, nuclei -> R, G, B
else:
    nuclei = img                      # fallback: assume single-channel image
    rgb = np.stack([img] * 3, axis=-1)

# Simple grey-level thresholding: Otsu threshold on the nuclear channel.
# For a manual threshold, replace the next line with e.g. threshold = 1000.
threshold = float(threshold_otsu(nuclei.astype(np.float64)))

# Binary mask: True where the nuclear signal is above the threshold.
nuclei_mask = nuclei > threshold

# Count cells: each connected component in the binary mask is counted as one nucleus/cell.
_, n_cells = label(nuclei_mask)

# Rescale the RGB display image to [0, 1] without modifying the original image.
rgb = rgb.astype(np.float64)
rgb = (rgb - rgb.min()) / (rgb.max() - rgb.min() + 1e-12)

# Create a transparent yellow overlay only where nuclei were detected.
overlay = np.zeros((*nuclei_mask.shape, 4), dtype=np.float64)
overlay[nuclei_mask] = [1.0, 1.0, 0.0, 0.45]

# Output 1: original image with segmented nuclei overlaid.
fig, ax = plt.subplots(figsize=(8, 8))
ax.imshow(rgb)
ax.imshow(overlay)
ax.set_title(f"Segmented cells: {n_cells}")
ax.axis("off")
plt.show()

# Output 2: Markdown table with requested columns.
notes = (
    "Assumes channel order: 0=nuclei, 1=tubulin, 2=actin, 3=YAP/TAZ; "
    "Otsu threshold on nuclear channel; connected components counted; "
    "no size/shape filtering; merged nuclei may be undercounted."
)

if n_cells == 0:
    notes += " No cells detected; consider manual threshold adjustment."

# Escape pipe characters in the filename so the Markdown table remains valid.
safe_filename = str(filename).replace("|", "\\|")

table = f"""| Input filename | Thresholding method used | Thresholding value used | Number of cells | Notes |
|---|---|---|---|---|
| {safe_filename} | Otsu | {threshold:.3g} | {n_cells} | {notes} |
"""

display(Markdown(table))
