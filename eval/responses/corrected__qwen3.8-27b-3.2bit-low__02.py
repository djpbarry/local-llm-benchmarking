import numpy as np
from skimage.filters import threshold_otsu
from skimage.measure import label
import matplotlib.pyplot as plt

# ------------------------------------------------------------------
# 1. Extract the nuclear (Hoechst) channel
# ------------------------------------------------------------------
nuc = img[..., 0]  # 2D array of nuclear intensity

# ------------------------------------------------------------------
# 2. Segment nuclei using Otsu's threshold (automatic)
# ------------------------------------------------------------------
# Otsu finds the threshold that maximises between-class variance,
# well-suited for bright objects on a dark background.
thresh = threshold_otsu(nuc)
mask = nuc > thresh  # True wherever a nucleus is present

# ------------------------------------------------------------------
# 3. Count cells via connected-component labelling
# ------------------------------------------------------------------
# Each distinct blob of True pixels is one (or a cluster of) nucleus.
labeled = label(mask)
n_cells = labeled.max()  # labels are 1-based; 0 is background

# ------------------------------------------------------------------
# 4. Visualise: overlay the binary mask on the original RGB image
# ------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(10, 8))
ax.imshow(img, cmap="gray")                        # show original image
ax.imshow(mask, cmap="autumn", alpha=0.4)          # overlay segmentation in red/orange
ax.set_title(f"Segmented nuclei (Otsu threshold = {thresh:.0f})")
ax.axis("off")
plt.show()

# ------------------------------------------------------------------
# 5. Print summary table in Markdown
# ------------------------------------------------------------------
notes = "Touching nuclei may be merged into single blobs; count is a lower bound."
table = f"""
| Parameter | Value |
|-----------|-------|
| Input filename | `{filename}` |
| Thresholding method | Otsu |
| Threshold value | {thresh:.1f} |
| Number of cells | {n_cells} |
| Notes | {notes} |
"""
print(table)
