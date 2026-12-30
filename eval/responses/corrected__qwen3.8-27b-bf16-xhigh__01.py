# Single Jupyter cell to count cells using the nuclear channel
import numpy as np
import matplotlib.pyplot as plt
from scipy import ndimage
from skimage.filters import threshold_otsu
from IPython.display import display, Markdown

# ----------------------------------------------------------------------
# 1. Use the nuclear channel only
# ----------------------------------------------------------------------
nuc = img[..., 0]  # Hoechst / nuclei channel

# Helper: convert any-channel image to 8-bit for display.
# Percentile stretching makes the overlay robust to 16-bit images.
def to_uint8(channel):
    c = channel.astype(np.float32)
    lo, hi = np.percentile(c, [2, 98])
    if hi <= lo:
        return np.zeros(c.shape, dtype=np.uint8)
    c = np.clip((c - lo) / (hi - lo), 0.0, 1.0)
    return (c * 255).astype(np.uint8)

# ----------------------------------------------------------------------
# 2. Make a displayable RGB version of the original image.
#    Only three channels can be shown as RGB, so use the first three.
# ----------------------------------------------------------------------
rgb = np.stack([to_uint8(img[..., i]) for i in range(3)], axis=-1)

# ----------------------------------------------------------------------
# 3. Segment nuclei using simple global grey-level thresholding.
#    Otsu automatically chooses a threshold between background and nuclei.
# ----------------------------------------------------------------------
threshold = float(threshold_otsu(nuc))  # automatic Otsu threshold
mask = nuc > threshold                  # nuclei should be bright

# Fill small holes inside detected nuclei
mask = ndimage.binary_fill_holes(mask)

# ----------------------------------------------------------------------
# 4. Count connected components in the nuclear mask
# ----------------------------------------------------------------------
labels, n_raw = ndimage.label(mask)

# Remove tiny objects that are likely noise rather than nuclei
min_area = 10  # minimum nucleus area in pixels
if n_raw > 0:
    areas = ndimage.sum(mask, labels, index=np.arange(1, n_raw + 1))
    keep = areas >= min_area
    mask = np.isin(labels, np.where(keep)[0] + 1)  # clean mask
    n_cells = int(np.count_nonzero(keep))
else:
    n_cells = 0

# ----------------------------------------------------------------------
# 5. Overlay segmented cells on the original image
# ----------------------------------------------------------------------
overlay = rgb.astype(np.float32)
green = np.array([0, 255, 0], dtype=np.float32)

# Draw a translucent green overlay where nuclei were detected
overlay[mask] = 0.6 * overlay[mask] + 0.4 * green
overlay = overlay.astype(np.uint8)

plt.figure(figsize=(10, 8))
plt.imshow(overlay)
plt.title("Segmented cells (green) on original image")
plt.axis("off")
plt.show()

# ----------------------------------------------------------------------
# 6. Print a markdown summary table
# ----------------------------------------------------------------------
fname = str(filename).replace("|", "\\|")  # avoid breaking the markdown table

notes = (
    "Overlay shows channels 0-2 as RGB. Otsu threshold on nuclear channel; "
    f"objects smaller than {min_area} px were removed; touching nuclei may be "
    "undercounted because no splitting method was used."
)

table = f"""
| Input filename | Thresholding method | Thresholding value | Number of cells | Notes |
|---|---|---|---|---|
| `{fname}` | Otsu global threshold | {threshold:.2f} | {n_cells} | {notes} |
"""

display(Markdown(table))
