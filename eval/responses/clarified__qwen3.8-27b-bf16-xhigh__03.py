# Count cells from the nuclear channel of a 4-channel fluorescence image.
# Assumes `img` is already loaded. If `filename` is not defined, a placeholder is used.

import numpy as np
import matplotlib.pyplot as plt
from skimage.filters import threshold_otsu
from skimage.measure import label
from IPython.display import display, Markdown

# Use the existing filename variable if it exists
filename = str(globals().get("filename", "unknown")).replace("|", "\\|")

# Convert to a numeric array and remove singleton dimensions
img = np.squeeze(np.asarray(img))

# If the image looks like (H, W, 4), move the channel axis to the front
# so that channels are indexed as img[channel, y, x].
if img.ndim == 3 and img.shape[-1] == 4 and img.shape[0] != 4:
    img = np.moveaxis(img, -1, 0)

# Select the nuclear channel (first channel); for 2D input, use the whole image
nuclei = img if img.ndim == 2 else img[0]

# Ensure the nuclei image is 2D; if extra dimensions remain, take the first plane
if nuclei.ndim != 2:
    nuclei = nuclei[0]

# Remove NaN/Inf values and use a common float type
nuclei = np.nan_to_num(nuclei, nan=0.0, posinf=0.0, neginf=0.0).astype(np.float32, copy=False)

# Simple global grey-level thresholding using Otsu's method
method = "Otsu"
try:
    threshold = float(threshold_otsu(nuclei))
except ValueError:
    threshold = 0.0  # fallback for constant or empty images

# Threshold, label connected components, and count components
mask = nuclei > threshold
labels = label(mask)
n_cells = int(labels.max())

# Build an RGB composite for display: nuclei = red, tubulin = green, actin = blue
h, w = nuclei.shape
rgb = np.zeros((h, w, 3), dtype=np.float32)

# Use the first three channels if available; otherwise repeat the nuclei image
if img.ndim == 3 and img.shape[0] >= 3:
    channels = [img[i] for i in range(3)]
else:
    channels = [nuclei] * 3

# Rescale each display channel to [0, 1] using the 1st-99th percentiles
for i, ch in enumerate(channels):
    ch = np.nan_to_num(np.asarray(ch, dtype=np.float32))
    lo, hi = np.percentile(ch, [1, 99])
    ch = (ch - lo) / (hi - lo) if hi > lo else np.zeros_like(ch)
    rgb[..., i] = np.clip(ch, 0, 1)

# Overlay the segmented nuclei in magenta on top of the RGB composite
overlay = rgb.copy()
overlay[mask] = 0.5 * rgb[mask] + 0.5 * np.array([1.0, 0.0, 1.0])

# Show the overlay
plt.figure(figsize=(8, 8))
plt.imshow(overlay)
plt.title(f"Segmented nuclei overlay: {n_cells} cells")
plt.axis("off")
plt.show()

# Prepare the requested Markdown table
notes = (
    "Channel 1 (nuclei/Hoechst) used for segmentation. "
    "Global Otsu threshold applied. "
    "No morphology, size filtering, or splitting of touching nuclei. "
    f"Original array shape: {img.shape}. "
    "RGB overlay shows channels 1-3 only; YAP/TAZ is not displayed."
)

table = f"""
| Input filename | Thresholding method used | Thresholding value used | Number of cells | Notes |
|---|---|---|---|---|
| {filename} | {method} | {threshold:.4g} | {n_cells} | {notes} |
"""

# Display the table as Markdown in the notebook
display(Markdown(table))
