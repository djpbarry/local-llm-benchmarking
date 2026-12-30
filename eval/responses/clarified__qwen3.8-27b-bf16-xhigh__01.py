# Paste into a notebook cell after `img` (and ideally `filename`) are already defined.
# Requires: numpy, matplotlib, scipy, scikit-image.

import numpy as np
import matplotlib.pyplot as plt
from scipy import ndimage
from skimage.filters import threshold_otsu

# Convert to a NumPy array and remove singleton dimensions, e.g. a Z = 1 axis.
img = np.asarray(img)
if img.ndim == 4:
    img = np.squeeze(img)

# -----------------------------------------------------------------------------
# 1. Select the nuclear channel: channel 0 = Hoechst.
#    Supports two common layouts:
#       (4, H, W)  -> channel-first
#       (H, W, 4)  -> channel-last
#    For normal microscopy images, H and W are much larger than 4.
# -----------------------------------------------------------------------------
if img.ndim == 3 and img.shape[0] == 4:
    nuclei = img[0]        # channel-first: (4, H, W)
elif img.ndim == 3 and img.shape[-1] == 4:
    nuclei = img[..., 0]   # channel-last: (H, W, 4)
else:
    nuclei = img           # fallback: assume img is already a 2D nuclear image

# -----------------------------------------------------------------------------
# 2. Simple grey-level thresholding on the nuclear channel.
#    Otsu automatically chooses a global threshold separating foreground/background.
# -----------------------------------------------------------------------------
try:
    threshold = threshold_otsu(nuclei)
    method = "Global Otsu"
except Exception:
    # Very simple fallback if Otsu cannot be computed.
    threshold = float(np.mean(nuclei) + np.std(nuclei))
    method = "Mean + 1 standard deviation"

# Binary mask: True = nuclear foreground, False = background.
binary = nuclei > threshold

# -----------------------------------------------------------------------------
# 3. Label connected regions and count nuclei.
#    Each connected binary region is treated as one cell nucleus.
# -----------------------------------------------------------------------------
labels, n_candidates = ndimage.label(binary)

# Remove very small objects that are likely noise, not cells.
min_area = 10  # minimum pixels per accepted nucleus
if n_candidates > 0:
    sizes = ndimage.sum(binary, labels, index=np.arange(1, n_candidates + 1))
    keep = np.where(sizes >= min_area)[0] + 1
else:
    keep = np.array([], dtype=int)

# Rebuild the binary mask containing only accepted nuclei.
binary = np.isin(labels, keep)

# Final cell count: one nucleus = one cell.
n_cells = len(keep)

# -----------------------------------------------------------------------------
# 4. Create a displayable RGB view of the original fluorescence image.
#    Use the three non-nuclear channels as red, green, blue:
#       channel 1 = Tubulin -> red
#       channel 2 = Actin   -> green
#       channel 3 = YAP/TAZ -> blue
#    This composite is only for display; counting uses only channel 0.
# -----------------------------------------------------------------------------
if img.ndim == 3 and img.shape[0] == 4:
    rgb = np.stack([img[1], img[2], img[3]], axis=-1)
elif img.ndim == 3 and img.shape[-1] == 4:
    rgb = np.stack([img[..., 1], img[..., 2], img[..., 3]], axis=-1)
else:
    # Fallback: show the nuclear channel as a greyscale image.
    rgb = np.stack([nuclei, nuclei, nuclei], axis=-1)

# Normalise each RGB channel to 0-1 for matplotlib.
rgb = rgb.astype(float)
for i in range(3):
    channel = rgb[..., i]
    rgb[..., i] = (channel - channel.min()) / (channel.max() - channel.min() + 1e-12)

# -----------------------------------------------------------------------------
# 5. Overlay the segmented nuclei on the original fluorescence image.
# -----------------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(8, 8))
ax.imshow(rgb)

# Draw a red contour around each accepted nucleus.
ax.contour(binary, [0.5], colors="red", linewidths=1)

ax.set_title(f"Segmented cells: {n_cells}")
ax.axis("off")
plt.show()

# -----------------------------------------------------------------------------
# 6. Output a Markdown summary table.
# -----------------------------------------------------------------------------
# Use the notebook's `filename` variable if it exists, otherwise use a fallback.
try:
    filename
except NameError:
    filename = "unknown"

notes = (
    f"{method} applied to channel 0 (Hoechst); "
    f"{n_candidates - n_cells} object(s) smaller than {min_area} px removed; "
    "touching nuclei may be undercounted."
)

print(f"""
| Input filename | Thresholding method | Thresholding value | Number of cells | Notes |
|---|---|---|---|---|
| {filename} | {method} | {threshold:.3f} | {n_cells} | {notes} |
""")
