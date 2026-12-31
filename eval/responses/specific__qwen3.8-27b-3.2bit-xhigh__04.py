# ---------------------------------------------------------------------
# Segment and count nuclei from channel 0 using simple Otsu thresholding.
# Assumes `img` is already loaded and `filename` is defined (or can be
# obtained from the image object).
# ---------------------------------------------------------------------
import cv2
import numpy as np
import matplotlib.pyplot as plt

# Use `filename` if it already exists; otherwise try image metadata.
if "filename" not in globals():
    filename = getattr(img, "filename", "unknown")

# ---------------------------------------------------------------------
# Prepare a 2D working image.
# Squeeze singleton axes (e.g. Z = 1), then take the first Z plane if
# a non-singleton Z axis remains.
# ---------------------------------------------------------------------
img_work = np.squeeze(np.asarray(img))

# If a Z axis is still present, analyse the first 2D plane.
if img_work.ndim == 4:
    img_work = img_work[0]

# If channels are stored first as (4, Y, X), move the channel axis last.
if img_work.ndim == 3 and img_work.shape[0] == 4:
    img_work = np.moveaxis(img_work, 0, -1)

# Does the last axis look like a channel axis?
has_channels = img_work.ndim == 3 and 2 <= img_work.shape[-1] <= 4

# Channel 0 is assumed to be Hoechst / nuclei.
# If no channel axis is present, treat the whole image as the nuclear image.
nuclear = img_work[..., 0] if has_channels else img_work

# Ensure the nuclear image is 2D before calling OpenCV functions.
if nuclear.ndim == 3:
    nuclear = nuclear[0]

# ---------------------------------------------------------------------
# Helper: convert a non-negative image/channel to 0-255 uint8.
# This is used for display and for Otsu thresholding.
# ---------------------------------------------------------------------
def to8(x):
    x = np.asarray(x, dtype=np.float32)
    mx = x.max()
    if mx == 0:
        return np.zeros_like(x, dtype=np.uint8)
    return np.clip(x / mx * 255.0, 0, 255).astype(np.uint8)

# ---------------------------------------------------------------------
# Simple grey-level thresholding: Otsu threshold on the nuclear channel.
# Pixels above the Otsu threshold are set to 255 (foreground/nuclei).
# ---------------------------------------------------------------------
nuc8 = to8(nuclear)
thr, mask = cv2.threshold(
    nuc8,
    0,   # ignored when using Otsu
    255, # foreground value
    cv2.THRESH_BINARY + cv2.THRESH_OTSU
)

# ---------------------------------------------------------------------
# Count cells as connected components.
# Background is label 0, so the number of cells is n_components - 1.
# ---------------------------------------------------------------------
n_components, _ = cv2.connectedComponents(mask, connectivity=8)
num_cells = max(n_components - 1, 0)

# ---------------------------------------------------------------------
# Build an RGB composite for the overlay.
# Red   = nuclei / Hoechst
# Green = tubulin
# Blue  = actin / phalloidin
# YAP/TAZ is not shown because only 3 RGB channels can be displayed.
# ---------------------------------------------------------------------
if has_channels:
    # Use the first three channels; YAP/TAZ is not displayed.
    ch = [to8(img_work[..., i]) for i in range(min(3, img_work.shape[-1]))]
    ch += [ch[-1]] * (3 - len(ch))  # pad if fewer than 3 channels are present
    rgb = np.stack(ch, axis=-1)
else:
    # Fallback: display the nuclear channel as a greyscale RGB image.
    rgb = np.stack([to8(nuclear)] * 3, axis=-1)

# ---------------------------------------------------------------------
# Overlay: draw contours of the segmented nuclei on the composite image.
# ---------------------------------------------------------------------
overlay = rgb.copy()
contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

if contours:
    # Green outlines around each segmented nucleus/cell.
    cv2.drawContours(overlay, contours, -1, (0, 255, 0), 2)

# Display the overlay.
fig, ax = plt.subplots(figsize=(8, 8))
ax.imshow(overlay)
ax.set_title(f"Segmented cells: {num_cells}")
ax.axis("off")
plt.show()

# ---------------------------------------------------------------------
# Markdown table with the requested columns.
# ---------------------------------------------------------------------
notes = (
    "Otsu thresholding on 8-bit normalized Hoechst channel; "
    "connected components counted without size filtering; "
    "RGB overlay uses Hoechst/Tubulin/Actin; YAP/TAZ not shown."
)

table = f"""
| Input filename | Thresholding method used | Thresholding value used | Number of cells | Notes |
|---|---|---|---|---|
| {filename} | Otsu (grayscale) | {thr:.2f} | {num_cells} | {notes} |
"""

print(table)
