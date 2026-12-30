# Requires scikit-image:
#   pip install scikit-image

import numpy as np
import matplotlib.pyplot as plt
from skimage.filters import threshold_otsu
from skimage.measure import label

# Make sure a filename variable exists for the results table.
# If your notebook already defines `filename`, this will not overwrite it.
try:
    filename
except NameError:
    filename = "unknown.tif"

# ------------------------------------------------------------------
# Extract the nuclear channel and prepare an RGB image for display.
#
# Assumed channel order:
#   channel 0: Nuclei / Hoechst
#   channel 1: Tubulin
#   channel 2: Actin / Phalloidin
#   channel 3: YAP/TAZ
# ------------------------------------------------------------------

# If `img` is already a single 2D image, treat it as the nuclear channel.
if img.ndim == 2:
    nuclei = img
    rgb = np.stack([img, img, img], axis=-1)

else:
    # Support the two common channel layouts:
    #   (4, H, W)  -> channels are the first axis
    #   (H, W, 4)  -> channels are the last axis
    #
    # If the shape is ambiguous, prefer the last axis.
    if img.shape[0] == 4 and img.shape[-1] != 4:
        ch_axis = 0
    elif img.shape[-1] == 4:
        ch_axis = -1
    else:
        ch_axis = 0 if img.shape[0] >= 3 else -1

    # We need at least 3 channels to display an RGB image.
    if img.shape[ch_axis] < 3:
        raise ValueError("Could not find a channel axis with at least 3 channels.")

    # Extract the nuclear channel, which is channel 0.
    nuclei = np.take(img, 0, axis=ch_axis)

    # Use channels 0-2 for the RGB display.
    # Channel 3, YAP/TAZ, is not shown in this simple overlay.
    rgb = np.take(img, [0, 1, 2], axis=ch_axis)

    # If channels were stored first, convert shape from (3, H, W) to (H, W, 3).
    if ch_axis == 0:
        rgb = np.moveaxis(rgb, 0, -1)

# ------------------------------------------------------------------
# Simple global grey-level thresholding of the nuclear channel.
#
# Otsu thresholding automatically selects a threshold from the image
# intensity histogram.
# ------------------------------------------------------------------

# Otsu needs at least two different intensity values.
if nuclei.max() > nuclei.min():
    threshold = float(threshold_otsu(nuclei))
else:
    # If all pixel values are identical, no meaningful Otsu threshold exists.
    threshold = float(nuclei.max())

# Create a binary nuclear mask.
# True = above threshold, i.e. likely nuclear pixels.
nuclear_mask = nuclei > threshold

# Count cells using connected-component labelling.
# Each connected nuclear region is counted as one cell.
labels = label(nuclear_mask)

# If there are no detected nuclei, labels.max() is 0.
n_cells = int(labels.max()) if labels.size > 0 else 0

# ------------------------------------------------------------------
# Overlay the segmented cells on the original image.
# ------------------------------------------------------------------

# Convert to float so that scaling does not modify the original image.
rgb = rgb.astype(float)

# Normalise each RGB channel independently so that all displayed
# channels are visible in the overlay.
rgb_max = rgb.max(axis=(0, 1), keepdims=True)
rgb_max = np.where(rgb_max > 0, rgb_max, 1.0)
rgb_display = np.clip(rgb / rgb_max, 0.0, 1.0)

# Plot the RGB image and draw red contours around segmented nuclei.
fig, ax = plt.subplots(figsize=(8, 8))
ax.imshow(rgb_display)
ax.contour(nuclear_mask.astype(float), levels=[0.5], colors="red", linewidths=1.0)
ax.set_title(f"Segmented cells: {n_cells}")
ax.axis("off")
plt.show()

# ------------------------------------------------------------------
# Create the Markdown results table.
# ------------------------------------------------------------------

# Prevent Markdown table breakage if the filename contains a pipe symbol.
safe_filename = str(filename).replace("|", "\\|")

# Table fields.
method = "Otsu"
notes = (
    "Nuclei = channel 0; count = connected components; "
    "no morphological cleanup; touching nuclei may be counted as one."
)

# Build the Markdown table as a string.
table = f"""
| Input filename | Thresholding method used | Thresholding value used | Number of cells | Notes |
|---|---|---|---|---|
| {safe_filename} | {method} | {threshold:.6g} | {n_cells} | {notes} |
""".strip()

# Print the table in Markdown format.
print(table)
