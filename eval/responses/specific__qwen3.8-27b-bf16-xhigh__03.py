import numpy as np
import matplotlib.pyplot as plt
from skimage.filters import threshold_otsu
from skimage.measure import label
from skimage.morphology import binary_erosion

# Assumes `img` and `filename` are already defined in the notebook.

# Convert to a NumPy array and remove singleton dimensions, e.g. extra T/Z axes.
img = np.squeeze(np.asarray(img))

# If the 4 channels are stored as the last axis (H, W, 4), move them to first axis (4, H, W).
# We avoid moving when shape[0] is already 4, because that usually means channel-first data.
if img.ndim == 3 and img.shape[0] != 4 and img.shape[-1] == 4:
    img = np.moveaxis(img, -1, 0)

# Select channel 0 = Hoechst/nuclei. If the input is already 2D, treat it as the nuclear image.
nuclei = img[0] if img.ndim == 3 and img.shape[0] == 4 else img
nuclei = np.squeeze(nuclei)

# Simple global grey-level thresholding: Otsu's method chooses the threshold automatically.
threshold = threshold_otsu(nuclei)
mask = nuclei > threshold  # True where nuclei are present.

# Count cells as connected foreground regions. This assumes one nucleus per cell.
labels = label(mask)
n_cells = int(labels.max())  # 0 if no foreground was found.

# Matplotlib cannot display 4 channels directly, so make a 2D projection of the original image.
# Summing all channels gives a simple grayscale representation of the original multichannel data.
original = img.astype(float).sum(axis=0) if img.ndim == 3 and img.shape[0] == 4 else img.astype(float)

# Make a thin outline from the binary mask to draw over the original image.
outline = mask & ~binary_erosion(mask)

# Overlay the segmented cell outlines on the original image projection.
fig, ax = plt.subplots(figsize=(8, 8))
ax.imshow(original, cmap="gray")              # original multichannel image, projected to 2D
ax.imshow(outline, alpha=0.7, cmap="autumn")  # segmented cell boundaries
ax.set_title(f"{n_cells} cells | Otsu threshold = {threshold:.2f}")
plt.show()

# Build a notes string for the markdown table.
notes = (
    f"Nuclear channel shape {nuclei.shape}; "
    "assumes one nucleus per cell; "
    "global Otsu grey-level threshold; "
    "raw connected-component count; "
    "no area filter or morphological cleanup; "
    "overlay uses a summed 2D projection of all channels."
)

# Output the result as a markdown table.
table = (
    "| Input filename | Thresholding method used | Thresholding value used | Number of cells | Notes |\n"
    "|---|---|---|---|---|\n"
    f"| {str(filename)} | Otsu global grey-level threshold | {threshold:.3f} | {n_cells} | {notes} |\n"
)
print(table)
