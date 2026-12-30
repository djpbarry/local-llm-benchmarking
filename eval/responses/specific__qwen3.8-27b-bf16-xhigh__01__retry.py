# Assumes `img` and `filename` are already defined in the notebook.
# Expected channel order: 0=nuclei/Hoechst, 1=tubulin, 2=actin/phalloidin, 3=YAP/TAZ.

import numpy as np
from scipy.ndimage import label
import matplotlib.pyplot as plt
from IPython.display import display, Markdown

# Remove unnecessary singleton axes, e.g. Z=1 or T=1.
img = np.squeeze(np.asarray(img))

# Extract the nuclear channel and build a simple RGB view for display.
# Display colours are chosen as: actin = red, tubulin = green, nuclei = blue.
if img.ndim == 3 and img.shape[-1] == 4:
    nuclei = img[..., 0]                 # Hoechst / nuclei channel
    rgb = img[..., [2, 1, 0]]            # actin, tubulin, nuclei -> R, G, B
elif img.ndim == 3 and img.shape[0] == 4:
    nuclei = img[0]                      # Hoechst / nuclei channel
    rgb = np.moveaxis(img[[2, 1, 0]], 0, -1)
else:
    # Fallback: treat input as a single-channel image.
    nuclei = img
    rgb = np.stack([img] * 3, axis=-1)

# Simple grey-level thresholding: compute an Otsu threshold on the nuclei channel.
# This implementation avoids requiring extra packages such as scikit-image.
def otsu_threshold(gray):
    # Work in float to handle 8/16-bit and floating-point data.
    gray = np.asarray(gray, dtype=np.float64)

    # If all pixel values are identical, no useful threshold exists.
    lo, hi = float(gray.min()), float(gray.max())
    if lo == hi:
        return hi

    # Build a histogram and use bin centers as representative pixel values.
    hist, edges = np.histogram(gray.ravel(), bins=256, range=(lo, hi))
    centers = (edges[:-1] + edges[1:]) / 2.0

    # Otsu criterion: maximise between-class variance.
    total = hist.sum()
    w0 = np.cumsum(hist)
    w1 = total - w0
    sum0 = np.cumsum(hist * centers)
    sum_total = (hist * centers).sum()

    valid = (w0 > 0) & (w1 > 0)
    mu0 = np.divide(sum0, w0, out=np.zeros_like(w0, dtype=float), where=w0 > 0)
    mu1 = np.divide(sum_total - sum0, w1, out=np.zeros_like(w1, dtype=float), where=w1 > 0)

    between_variance = np.where(valid, w0 * w1 * (mu0 - mu1) ** 2, 0.0)
    return float(centers[int(np.argmax(between_variance))])

# Threshold value used for segmentation.
threshold = otsu_threshold(nuclei)

# Binary mask: True where nuclear signal is above the threshold.
nuclei_mask = nuclei > threshold

# Count cells: each connected component in the binary mask is counted as one nucleus/cell.
_, n_cells = label(nuclei_mask)

# Rescale the RGB display image to [0, 1] for plotting.
rgb = rgb.astype(np.float64)
rgb = (rgb - rgb.min()) / (rgb.max() - rgb.min() + 1e-12)

# Make a transparent yellow overlay only where nuclei were detected.
overlay = np.zeros((*nuclei_mask.shape, 4), dtype=np.float64)
overlay[nuclei_mask] = [1.0, 1.0, 0.0, 0.45]

# Output 1: original image with segmented nuclei overlaid.
fig, ax = plt.subplots(figsize=(8, 8))
ax.imshow(rgb)
ax.imshow(overlay)
ax.set_title(f"Segmented cells: {n_cells}")
ax.axis("off")
plt.show()

# Output 2: markdown table with the requested columns.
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
