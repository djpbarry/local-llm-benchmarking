# --- Import dependencies ---
import numpy as np
import matplotlib.pyplot as plt
from skimage.filters import threshold_otsu   # Otsu's threshold
from skimage.measure import label             # Connected-component labelling

# --- Extract the nuclear (Hoechst) channel, index 0 ---
# img is expected to be (rows, cols, 4) as loaded from the 4-channel TIF
nuclear = img[:, :, 0]

# --- Simple grey-level thresholding (Otsu's method) ---
# Otsu automatically picks the threshold that maximises inter-class variance
threshold = threshold_otsu(nuclear)
binary = nuclear > threshold                  # True where nuclei are above threshold

# --- Count cells: each connected component in the mask = one cell ---
labeled = label(binary)
num_cells = labeled.max()                     # 0 means no cells found

# --- Build an overlay: nuclear channel (grey) + segmented cells (cyan) ---
# Start with a 3-channel RGB image so matplotlib can colour the overlay
overlay = np.stack([nuclear, nuclear, nuclear], axis=-1)  # grey copy
overlay[labeled > 0] = [0, 255, 255]                        # cyan for each cell

# --- Display original nuclear channel and the overlay side-by-side ---
fig, axes = plt.subplots(1, 2, figsize=(12, 5))
axes[0].imshow(nuclear, cmap="gray")
axes[0].set_title("Nuclear channel (Hoechst)")
axes[1].imshow(overlay)
axes[1].set_title(f"Segmented cells  (n = {num_cells})")
for ax in axes:
    ax.axis("off")
plt.tight_layout()
plt.show()

# --- Markdown summary table ---
table = f"""
| Field                  | Value                              |
|------------------------|------------------------------------|
| Input filename         | `{filename}`                       |
| Thresholding method    | Otsu's method (grey-level)         |
| Thresholding value     | {threshold:.1f}                    |
| Number of cells        | {num_cells}                        |
| Notes                  | Channel 0 (Hoechst) used; 2-D image; no morphological post-processing applied. |
"""
print(table)
