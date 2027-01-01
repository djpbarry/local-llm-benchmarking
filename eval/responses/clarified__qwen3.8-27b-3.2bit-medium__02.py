import numpy as np
import matplotlib.pyplot as plt
from skimage.filters import threshold_otsu
from scipy.ndimage import label

# ---------------------------------------------------------------
# Input filename (update to match your file)
# ---------------------------------------------------------------
filename = "cells.tif"          # <-- change to your actual path

# ---------------------------------------------------------------
# 1. Extract the nuclear channel (channel 0 = Hoechst)
#    img is assumed to be a numpy array of shape (4, H, W)
#    as typically produced by tifffile / imageio for
#    multi-channel TIF files.
# ---------------------------------------------------------------
nuclei = img[0]                 # 2D grayscale image of nuclei

# ---------------------------------------------------------------
# 2. Simple grey-level thresholding via Otsu's method
#    Otsu automatically picks the threshold that maximises
#    the between-class variance of the pixel intensities.
# ---------------------------------------------------------------
threshold_value = threshold_otsu(nuclei)   # scalar threshold
binary_mask = nuclei > threshold_value     # True = nucleus, False = background

# ---------------------------------------------------------------
# 3. Count cells using connected-component labelling
#    Each distinct blob of foreground pixels is one cell.
# ---------------------------------------------------------------
labeled_array, num_cells = label(binary_mask)   # labeled_array: int image; num_cells: int

# ---------------------------------------------------------------
# 4. Overlay the segmentation on the nuclear channel
#    The grayscale nuclei are shown underneath and the
#    labelled segments are painted on top in distinct colours.
# ---------------------------------------------------------------
fig, ax = plt.subplots(figsize=(8, 8))
ax.imshow(nuclei, cmap="gray")                       # background: raw nuclei
ax.imshow(labeled_array, cmap="tab20", alpha=0.4)    # foreground: coloured segments
ax.set_title(f"Cell segmentation overlay  (n = {num_cells})")
ax.axis("off")
plt.tight_layout()
plt.show()

# ---------------------------------------------------------------
# 5. Markdown summary table
# ---------------------------------------------------------------
table = f"""| Input filename | Thresholding method | Thresholding value | Number of cells | Notes |
|---|---|---|---|---|
| {filename} | Otsu | {threshold_value:.2f} | {num_cells} | Segmentation performed on nuclear (Hoechst) channel only. No morphological filtering or size-based filtering applied. |
"""
print(table)
