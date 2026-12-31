# Imports needed by the script
import numpy as np
import matplotlib.pyplot as plt
from scipy import ndimage               # connected-component labelling
from skimage.filters import threshold_otsu

# img is already loaded in the notebook; make it a NumPy array
img = np.asarray(img)

# Use the filename variable if it exists, otherwise use a placeholder
filename = filename if "filename" in globals() else "unknown.tif"

# ---------------------------------------------------------------------
# 1. Pick the nuclear channel and an RGB image for display
# ---------------------------------------------------------------------
# Channel 0 is assumed to be Hoechst (nuclei).
# Supports both (C, Y, X) and (Y, X, C) image layouts.
if img.ndim == 3 and img.shape[0] == 4:
    nuclei = img[0]                      # nuclear channel, shape (Y, X)
    rgb = img[:3].transpose(1, 2, 0)     # display channels, shape (Y, X, 3)
elif img.ndim == 3 and img.shape[-1] == 4:
    nuclei = img[..., 0]                 # nuclear channel, shape (Y, X)
    rgb = img[..., :3]                   # display channels, shape (Y, X, 3)
else:
    nuclei = img                         # fallback: assume a single channel
    rgb = np.stack([img, img, img], axis=-1)

# Normalise the display image to the 0-1 range for matplotlib
rgb = np.asarray(rgb, dtype=float)
if rgb.size > 0 and rgb.max() > 0:
    rgb /= rgb.max()
rgb = np.clip(rgb, 0.0, 1.0)

# ---------------------------------------------------------------------
# 2. Simple grey-level thresholding: Otsu's method
# ---------------------------------------------------------------------
# If the nuclear channel has no variation, avoid calling threshold_otsu
if nuclei.size == 0 or nuclei.min() == nuclei.max():
    threshold = float(nuclei.max()) if nuclei.size > 0 else 0.0
    mask = nuclei > threshold
else:
    threshold = threshold_otsu(nuclei)
    mask = nuclei > threshold

# ---------------------------------------------------------------------
# 3. Count cells from the binary mask
# ---------------------------------------------------------------------
# Each connected component is counted as one cell
labels, n_cells = ndimage.label(mask)

# ---------------------------------------------------------------------
# 4. Overlay: colour-coded cells on the original RGB image
# ---------------------------------------------------------------------
if n_cells > 0:
    # Use a different colour for each detected cell
    cell_rgb = plt.cm.viridis(labels / n_cells)[..., :3]
    cell_rgb = cell_rgb * (labels > 0)   # keep the background uncoloured
else:
    cell_rgb = np.zeros_like(rgb, dtype=float)

# Blend 70% original image with 30% segmentation colours
overlay = 0.7 * rgb + 0.3 * cell_rgb

# Show the overlay
plt.figure(figsize=(8, 8))
plt.imshow(overlay)
plt.title("Segmented cells")
plt.axis("off")
plt.show()

# ---------------------------------------------------------------------
# 5. Markdown summary table
# ---------------------------------------------------------------------
notes = ("Channel 0 assumed to be Hoechst; Otsu threshold; "
         "connected components counted as cells; "
         "first 3 channels used as RGB.")

table = f"""
| Input filename | Thresholding method used | Thresholding value used | Number of cells | Notes |
|---|---|---|---|---|
| {filename} | Otsu | {threshold:.6g} | {n_cells} | {notes} |
"""
print(table)
