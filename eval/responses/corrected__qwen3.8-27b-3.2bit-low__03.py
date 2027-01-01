import numpy as np
from skimage import filters, measure
import matplotlib.pyplot as plt

# --- 1. Extract the nuclear channel (Hoechst) ---
nuc = img[..., 0]

# --- 2. Compute a global threshold using Otsu's method ---
#     Otsu finds the threshold that maximises between-class variance,
#     which works well for bimodal images (bright objects on dark bg).
thresh = filters.threshold_otsu(nuc)

# --- 3. Binarise: pixels above the threshold are considered nuclei ---
binary = nuc > thresh

# --- 4. Label connected components ---
#     Each labelled region corresponds to one (or more, if touching) nucleus.
labeled = measure.label(binary)
n_cells = labeled.max()  # number of distinct labelled regions

# --- 5. Create an overlay of contours on the original RGB image ---
#     We use find_contours to trace the boundaries of each labelled region.
contours = measure.find_contours(labeled, level=0.5)

fig, ax = plt.subplots(figsize=(8, 6))
ax.imshow(img[..., :3])  # display the RGB channels
for contour in contours:
    # Each contour is an (N, 2) array of (row, col) coordinates
    ax.plot(contour[:, 1], contour[:, 0], color='red', linewidth=0.5)
ax.set_title(f"Segmented nuclei  (n = {n_cells})", fontsize=12)
ax.axis('off')
plt.tight_layout()
plt.show()

# --- 6. Print a summary table in Markdown ---
#     Note: because some nuclei are touching, the connected-component
#     count is likely an undercount (merged blobs counted as one).
notes = "Some nuclei are touching; touching nuclei are merged and will undercount the true number."
print(f"""
| Input filename | Thresholding method | Thresholding value | Number of cells | Notes |
|---|---|---|---|---|
| {filename} | Otsu | {thresh:.1f} | {n_cells} | {notes} |
""")
