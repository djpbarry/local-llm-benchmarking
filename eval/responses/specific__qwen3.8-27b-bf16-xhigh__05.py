# Requires scikit-image:
#   pip install scikit-image

import numpy as np
import matplotlib.pyplot as plt
from skimage.filters import threshold_otsu
from skimage.measure import label

# ------------------------------------------------------------------
# 0) Make sure `filename` exists for the results table
# ------------------------------------------------------------------
try:
    filename
except NameError:
    filename = "unknown.tif"

# ------------------------------------------------------------------
# 1) Extract the nuclear channel and prepare an RGB display image
# ------------------------------------------------------------------
# The nuclear channel is channel 0:
#   0 = Nuclei/Hoechst
#   1 = Tubulin
#   2 = Actin
#   3 = YAP/TAZ
if img.ndim == 2:
    # Fallback: if a single 2D image is provided, use it as the nuclei channel
    nuclei = img
    rgb = np.stack([img, img, img], axis=-1)
else:
    # Determine the channel axis.
    # Common layouts:
    #   (4, H, W)  -> channel axis = 0
    #   (H, W, 4)  -> channel axis = -1
    #
    # If both first and last axes are length 4, this heuristic prefers the last axis.
    # For unusual images, manually set ch_axis to 0 or -1 if needed.
    if img.shape[0] == 4 and img.shape[-1] != 4:
        ch_axis = 0
    elif img.shape[-1] == 4:
        ch_axis = -1
    else:
        # Fallback for 3-channel images or unusual layouts
        ch_axis = 0 if img.shape[0] in (3, 4) else -1

    # Safety check: we need at least 3 channels for RGB display
    if img.shape[ch_axis] < 3:
        raise ValueError("Could not find a channel axis with at least 3 channels.")

    # Extract nuclei channel: channel 0
    nuclei = np.take(img, 0, axis=ch_axis)

    # Use channels 0-2 for display; YAP/TAZ is not shown directly
    rgb = np.take(img, [0, 1, 2], axis=ch_axis)

    # If channels are stored first, convert (3,H,W) to (H,W,3) for imshow
    if ch_axis == 0:
        rgb = np.moveaxis(rgb, 0, -1)

# ------------------------------------------------------------------
# 2) Simple global grey-level thresholding of the nuclear channel
# ------------------------------------------------------------------
# Otsu thresholding chooses a global grey-level cut automatically
# from the pixel-intensity histogram of the nuclear channel.
if nuclei.max() > nuclei.min():
    threshold = threshold_otsu(nuclei)
else:
    # If all pixel values are identical, Otsu is undefined
    threshold = float(nuclei.max())

# Binary nuclear mask: True where nuclei are present
nuclear_mask = nuclei > threshold

# Count cells as connected components in the nuclear mask.
# Each connected nucleus is counted as one cell.
labels, n_cells = label(nuclear_mask)

# ------------------------------------------------------------------
# 3) Overlay segmentation on the original image
# ------------------------------------------------------------------
# Normalise each RGB channel independently so that all displayed channels are visible
rgb = rgb.astype(float)
chan_max = np.nanmax(rgb, axis=(0, 1), keepdims=True)
chan_max = np.where(np.isfinite(chan_max) & (chan_max > 0), chan_max, 1.0)
rgb_display = np.clip(rgb / chan_max, 0.0, 1.0)

# Show the original RGB image and draw red contours around segmented cells
fig, ax = plt.subplots(figsize=(8, 8))
ax.imshow(rgb_display)
ax.contour(nuclear_mask.astype(float), levels=[0.5], colors="red", linewidths=1.0)
ax.set_title(f"Segmented cells: {n_cells}")
ax.axis("off")
plt.show()

# ------------------------------------------------------------------
# 4) Markdown results table
# ------------------------------------------------------------------
# Avoid breaking the Markdown table if the filename contains a pipe character
safe_filename = str(filename).replace("|", "\\|")

method = "Otsu"
notes = (
    "Nuclei = channel 0; count = connected components; "
    "no morphological cleanup; RGB display uses channels 0-2; "
    "touching nuclei may be counted as one."
)

table = f"""
| Input filename | Thresholding method used | Thresholding value used | Number of cells | Notes |
|---|---|---|---|---|
| {safe_filename} | {method} | {threshold:.6g} | {n_cells} | {notes} |
"""

# Print the table in Markdown format
print(table.strip())
