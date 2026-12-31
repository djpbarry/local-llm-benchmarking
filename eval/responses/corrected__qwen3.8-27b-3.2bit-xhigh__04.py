# Imports needed for the segmentation, overlay and table
import numpy as np
import matplotlib.pyplot as plt
from scipy.ndimage import label

# ---------------------------------------------------------------------
# 1. Use the nuclear channel (Hoechst) for cell counting
# ---------------------------------------------------------------------
nuc = img[..., 0]

# ---------------------------------------------------------------------
# 2. Simple grey-level thresholding: Otsu's method
#    Implemented directly with NumPy so no extra image package is needed
# ---------------------------------------------------------------------
# Get the grey levels present in the nuclear channel and their counts
vals, counts = np.unique(nuc, return_counts=True)

# If the nuclear channel has no contrast, thresholding cannot work
if len(vals) == 1:
    thr = float(vals[0])
    method = "Otsu (not applicable: constant channel)"
else:
    total = counts.sum()
    vals_f = vals.astype(float)
    total_sum = np.sum(vals_f * counts)

    # Otsu tests each grey level as a candidate threshold.
    # Exclude the last grey level because it would leave no background pixels.
    w0 = np.cumsum(counts[:-1])                  # number of pixels in class 0
    sum0 = np.cumsum(vals_f[:-1] * counts[:-1])  # intensity sum in class 0

    # Mean intensity of the two classes for each candidate threshold
    mean0 = sum0 / w0
    mean1 = (total_sum - sum0) / (total - w0)

    # Between-class variance; Otsu maximizes this quantity
    var = w0 * (total - w0) * (mean0 - mean1) ** 2

    # Threshold value with maximum between-class variance
    thr = float(vals_f[np.argmax(var)])
    method = "Otsu"

# ---------------------------------------------------------------------
# 3. Segment nuclei as bright pixels above the threshold
# ---------------------------------------------------------------------
mask = nuc > thr

# ---------------------------------------------------------------------
# 4. Count cells as connected components in the binary mask
#    Note: if nuclei are touching, they may form one component
# ---------------------------------------------------------------------
labels, n_cells = label(mask)
n_cells = int(n_cells)

# ---------------------------------------------------------------------
# 5. Overlay the segmented cells on an RGB composite of the image
#    Display actin as red, tubulin as green, nuclei as blue.
#    YAP/TAZ is omitted because RGB can only display three channels.
# ---------------------------------------------------------------------
rgb = img[..., [2, 1, 0]].astype(float)

# Normalize the composite for display so 16-bit images are not clipped
rgb_max = np.max(rgb)
if rgb_max > 0:
    rgb = rgb / rgb_max

plt.figure(figsize=(10, 8))
plt.imshow(rgb)
plt.contour(mask, levels=[0.5], colors="yellow", linewidths=1.0)
plt.title(f"Segmented nuclei: {n_cells} cells")
plt.axis("off")
plt.show()

# ---------------------------------------------------------------------
# 6. Print a markdown summary table
# ---------------------------------------------------------------------
# Sanitize filename so pipes do not break the markdown table
safe_filename = str(filename).replace("|", "/").replace("\n", " ")

notes = (
    "Nuclei segmented by thresholding the Hoechst channel. "
    "Touching nuclei may merge into one connected component, so the count may be an underestimate."
)

table = f"""| Input filename | Thresholding method used | Thresholding value used | Number of cells | Notes |
|---|---|---|---|---|
| {safe_filename} | {method} | {thr} | {n_cells} | {notes} |
"""

# Print the raw markdown table
print(table)
