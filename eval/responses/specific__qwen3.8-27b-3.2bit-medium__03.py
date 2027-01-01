# ── Imports ────────────────────────────────────────────────────────────────
from skimage import measure, filters          # thresholding + contour tools
import matplotlib.pyplot as plt
import numpy as np

# ── Extract the nuclear (Hoechst) channel ──────────────────────────────────
# img is expected to be a 4-D array with shape (4, H, W); channel 0 = nuclei
nuclei = img[0]

# ── Simple grey-level thresholding (Otsu's method) ─────────────────────────
# Otsu picks the threshold that maximises between-class variance
threshold = filters.threshold_otsu(nuclei)
binary    = nuclei > threshold                # 2-D boolean mask

# ── Label connected components → each blob is one cell ─────────────────────
labels    = measure.label(binary)
num_cells = labels.max()                      # 0 is background, so max = count

# ── Overlay: nuclear channel + red contours around each cell ───────────────
fig, ax = plt.subplots(figsize=(8, 8))
ax.imshow(nuclei, cmap='gray')                 # base image (nuclear channel)
for contour in measure.find_contours(labels, 0.5):   # draw boundary of each cell
    ax.plot(contour[:, 1], contour[:, 0], color='red', lw=1)
ax.set_title(f'Segmented cells: {num_cells}')
ax.axis('off')
plt.show()

# ── Markdown summary table ─────────────────────────────────────────────────
notes = (
    f"Channel 0 (Hoechst) used for segmentation. "
    f"Image shape: {img.shape}. "
    f"Binary mask shape: {binary.shape}."
)
table = (
    "| Input filename | Thresholding method | Threshold value | Number of cells | Notes |\n"
    "|---|---|---|---|---|\n"
    f"| `{filename}` | Otsu | {threshold:.4f} | {num_cells} | {notes} |\n"
)
print(table)
