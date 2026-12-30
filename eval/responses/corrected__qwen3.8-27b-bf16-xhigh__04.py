# This single notebook cell assumes `img` and `filename` are already defined.
import numpy as np
import matplotlib.pyplot as plt
from scipy import ndimage as ndi
from skimage.filters import threshold_otsu

# ------------------------------------------------------------------
# 1. Segment nuclei using the nuclear channel and grey-level thresholding
# ------------------------------------------------------------------

# Use only the Hoechst nuclear channel for segmentation
nuc = img[..., 0]

# Otsu chooses a global grey-level threshold that separates bright nuclei
# from the darker background
threshold = threshold_otsu(nuc)

# Create a binary mask: True where the grey level is above the threshold
nuclear_mask = nuc > threshold

# Fill small holes inside nuclei so each nucleus becomes one filled object
nuclear_mask = ndi.binary_fill_holes(nuclear_mask)

# Label each connected foreground object as a separate integer label
labels, n_raw_objects = ndi.label(nuclear_mask)

# Remove very small objects that are more likely to be noise than nuclei
min_area = 20

# Calculate the size of each labelled object
object_sizes = ndi.sum(
    nuclear_mask,
    labels,
    index=np.arange(1, n_raw_objects + 1)
)

# Keep only objects with area >= min_area
keep_labels = np.nonzero(object_sizes >= min_area)[0] + 1

# Zero out labels that were removed, then relabel remaining cells as 1...N
labels = np.isin(labels, keep_labels).astype(np.int32)
labels, n_cells = ndi.label(labels)

# ------------------------------------------------------------------
# 2. Display an overlay of the segmented cells on the original image
# ------------------------------------------------------------------

# Use the first three channels as an RGB view.
# Ignore the fourth channel to avoid it being treated as an alpha channel.
rgb = img[..., :3].astype(float)

# Normalize each channel independently to 0-1 for display
for c in range(3):
    channel_max = rgb[..., c].max()
    if channel_max > 0:
        rgb[..., c] /= channel_max

# Show the original image with a semi-transparent coloured overlay
# for each labelled nucleus
plt.figure(figsize=(10, 8))
plt.imshow(rgb, interpolation="nearest")
plt.imshow(
    np.ma.masked_equal(labels, 0),
    cmap="tab20",
    alpha=0.35,
    interpolation="nearest"
)
plt.title(f"Segmented nuclei: {n_cells} cells")
plt.axis("off")
plt.show()

# ------------------------------------------------------------------
# 3. Print a markdown results table
# ------------------------------------------------------------------

method = "Otsu global grey-level threshold"
notes = (
    "Hoechst channel only; connected components counted; "
    "blobs <20 px ignored; touching nuclei may merge and be undercounted."
)

print(f"""| Input filename | Thresholding method used | Thresholding value used | Number of cells | Notes |
|---|---|---:|---:|---|
| {filename} | {method} | {threshold:.2f} | {n_cells} | {notes} |""")
