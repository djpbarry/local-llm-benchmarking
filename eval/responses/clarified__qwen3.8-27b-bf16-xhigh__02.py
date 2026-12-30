# Requires: numpy, matplotlib, scikit-image, scipy
import numpy as np
import matplotlib.pyplot as plt
from skimage.filters import threshold_otsu
from scipy.ndimage import label

# img and filename are assumed to already exist in the notebook.
img = np.asarray(img)

# ----------------------------------------------------------------------
# Extract the nuclear (Hoechst) channel, assumed to be channel 0.
# ----------------------------------------------------------------------
# Handle two common multichannel layouts:
#   (height, width, 4) or (4, height, width)
if img.ndim == 3 and img.shape[-1] == 4:
    nuc = img[..., 0]                         # channel 0 = nuclei
elif img.ndim == 3 and img.shape[0] == 4:
    nuc = img[0, ...]                         # channel 0 = nuclei
else:
    nuc = img                                 # single-channel fallback

# ----------------------------------------------------------------------
# Simple grey-level thresholding using Otsu's method.
# ----------------------------------------------------------------------
t = threshold_otsu(nuc)                       # automatic threshold
mask = nuc > t                                # binary nuclei mask

# ----------------------------------------------------------------------
# Count cells as connected components in the binary mask.
# ----------------------------------------------------------------------
lab, _ = label(mask)                          # label each connected blob
sizes = np.bincount(lab.ravel())              # pixel count per blob
sizes[0] = 0                                  # ignore background label
keep = np.where(sizes > 10)[0]                # remove tiny noise blobs
n = len(keep)                                 # number of detected cells
mask = np.isin(lab, keep)                     # cleaned mask for display

# ----------------------------------------------------------------------
# Overlay the segmented cells on the original nuclear image.
# ----------------------------------------------------------------------
plt.figure(figsize=(8, 8))
plt.imshow(nuc, cmap="gray")                  # original nuclear channel
plt.contour(mask, colors="red")               # red outlines of cells
plt.title(f"Detected cells: {n}")
plt.show()

# ----------------------------------------------------------------------
# Markdown summary table.
# ----------------------------------------------------------------------
notes = ("Nuclear channel used; bright nuclei on dark background; "
         "cells counted as nuclei; blobs <10 px ignored; "
         "touching nuclei may be undercounted.")

print(f"""
| Input filename | Thresholding method used | Thresholding value used | Number of cells | Notes |
|---|---|---:|---:|---|
| {filename} | Otsu's method | {t:.4g} | {n} | {notes} |
""")
