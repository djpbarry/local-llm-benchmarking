# --- Imports ---
import numpy as np
from skimage import measure, filters
import matplotlib.pyplot as plt

# --- Extract the nuclear (Hoechst) channel ---
# img is assumed to have shape (H, W, 4); channel index 0 = Nuclei
nuclei = img[:, :, 0]

# --- Simple grey-level thresholding via Otsu's method ---
# Automatically picks the threshold that maximises between-class variance
threshold = filters.threshold_otsu(nuclei)
binary = nuclei > threshold          # True where nuclei are present

# --- Count cells using connected-component labelling ---
# Each distinct blob (label > 0) is one cell; background is label 0
labels, num_cells = measure.label(binary, return_num=True)

# --- Overlay: show nuclei channel with cell boundaries drawn on top ---
fig, ax = plt.subplots(figsize=(8, 8))
ax.imshow(nuclei, cmap='gray')       # background: the nuclear channel
# find_contours returns pixel coordinates for each cell's boundary
for c in measure.find_contours(labels, 1.0):
    ax.plot(c[:, 1], c[:, 0], 'r-', lw=1)   # red outline per cell
ax.set_title(f"Segmented cells (n = {num_cells})")
ax.axis('off')
plt.tight_layout()
plt.show()

# --- Markdown summary table (one row, columns as requested) ---
method  = "Otsu's thresholding"
value   = f"{threshold:.1f}"
notes   = "Threshold applied to nuclear (Hoechst) channel; connected-component labelling used for counting"

table = (
    "| Input filename | Thresholding method | Thresholding value | Number of cells | Notes |\n"
    "|---|---|---|---|---|\n"
    f"| `{filename}` | {method} | {value} | {num_cells} | {notes} |"
)
print(table)
